"""Run the registered source-helper comparison and separate supplied-pair audit."""
import ast,hashlib,io,json,random,tokenize,warnings
from pathlib import Path
from source_loader import load
from repair import insert_comments
ROOT=Path(__file__).resolve().parent
SKIP={tokenize.ENCODING,tokenize.COMMENT,tokenize.NL,tokenize.NEWLINE,tokenize.INDENT,tokenize.DEDENT,tokenize.ENDMARKER}

def sha(text):return hashlib.sha256(text.encode()).hexdigest()

def lex(code):return [t for t in tokenize.generate_tokens(io.StringIO(code).readline) if t.type not in SKIP]

def receipt(original,original_line,changed,label):
    result=dict(label=label,parse_ok=False,compile_ok=False,ast_equal=False,tokens_equal=False,expected_line=None,strict_correct=None,outside_tolerance=None,error=None)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',SyntaxWarning)
            before=ast.parse(original);after=ast.parse(changed);result['parse_ok']=True
            compile(changed,'<receipt-case>','exec');result['compile_ok']=True
        result['ast_equal']=ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False)
        a=lex(original);b=lex(changed);result['tokens_equal']=[(t.type,t.string) for t in a]==[(t.type,t.string) for t in b]
        if result['tokens_equal']:
            lines={b[i].start[0] for i,t in enumerate(a) if t.start[0]==original_line}
            if len(lines)==1:
                expected=next(iter(lines));result.update(expected_line=expected,strict_correct=label==expected,outside_tolerance=abs(label-expected)>2)
    except (SyntaxError,tokenize.TokenError,IndentationError,ValueError) as error:result['error']=dict(type=type(error).__name__,message=str(error))
    return result

def main():
    for name,h in json.loads((ROOT/'seal.json').read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
    source=load();cohort=json.loads((ROOT/'data/cohort.json').read_text());rows=[]
    for case in cohort:
        code=case['code'];line=case['line']
        for strength in [1,2,4,8]:
            comments=[f'# receipt audit comment {i+1}' for i in range(strength)]
            for seed in [11,29,47]:
                random.seed(seed)
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',SyntaxWarning)
                    original_code,original_label=source(code,line,strength,comments)
                    candidate_code,candidate_label,sites=insert_comments(code,line,strength,comments,seed)
                rows.append(dict(id=f"{case['id']}/N{strength}/S{seed}",case=case['id'],fault=case['fault'],strength=strength,seed=seed,sites=sites,original_label=line,source=dict(code=original_code,sha256=sha(original_code),**receipt(code,line,original_code,original_label)),candidate=dict(code=candidate_code,sha256=sha(candidate_code),**receipt(code,line,candidate_code,candidate_label))))
    secondary=[]
    for pair in json.loads((ROOT/'data/pregenerated.json').read_text()):
        original=pair['original'];changed=pair['changed'];before=original['buggy_code'];after=changed['buggy_code'];label=changed['line_no']
        secondary.append(dict(id=pair['id'],fault=pair['fault'],strength=pair['strength'],raw=receipt(before,original['line_no'],after,label),stripped=receipt(before.strip(),original['line_no'],after.strip(),label)))
    def counts(arm):
        return dict(rows=len(rows),verified=sum(r[arm]['expected_line'] is not None for r in rows),strict_errors=sum(r[arm]['strict_correct'] is False for r in rows),beyond_two=sum(r[arm]['outside_tolerance'] is True for r in rows),parse_failures=sum(not r[arm]['parse_ok'] for r in rows),compile_failures=sum(not r[arm]['compile_ok'] for r in rows),ast_changes=sum(not r[arm]['ast_equal'] for r in rows),token_changes=sum(not r[arm]['tokens_equal'] for r in rows))
    summary=dict(base_cases=len(cohort),pairs=len(rows),source=counts('source'),candidate=counts('candidate'),fixed=sum(r['source']['strict_correct'] is False and r['candidate']['strict_correct'] is True for r in rows),regressions=sum(r['source']['strict_correct'] is True and r['candidate']['strict_correct'] is False for r in rows),secondary_pairs=len(secondary),scope='Restricted comment-only source/label contract; no model inference, general equivalence proof or paper-wide accuracy claim')
    (ROOT/'analysis/primary.json').write_text(json.dumps(dict(summary=summary,rows=rows),separators=(',',':'))+'\n')
    (ROOT/'analysis/secondary.json').write_text(json.dumps(secondary,indent=2)+'\n')
    print(summary)

if __name__=='__main__':main()
