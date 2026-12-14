"""Independently reconstruct old-line identities and token/AST receipts."""
import ast,hashlib,io,json,random,tokenize,warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parent
IGNORED={'ENCODING','COMMENT','NL','NEWLINE','INDENT','DEDENT','ENDMARKER'}

def expected_line(code,line,sites,reverse):
    identities=list(range(1,len(code.splitlines())+1))
    for pos in (list(reversed(sites)) if reverse else sites):identities.insert(pos-1,None)
    return identities.index(line)+1

def main():
    data=json.loads((ROOT/'analysis/primary.json').read_text());cohort=json.loads((ROOT/'data/cohort.json').read_text());cases={r['id']:r for r in cohort};ids=set();source_hashes={}
    for r in data['rows']:
        assert r['id'] not in ids;ids.add(r['id']);case=cases[r['case']];code=case['code'];line=case['line']
        tree=ast.parse(code);sites=sorted({n.lineno for n in ast.walk(tree) if hasattr(n,'lineno')});random.Random(r['seed']).shuffle(sites);sites=sorted(sites[:r['strength']]);assert sites==r['sites']
        for arm in ['source','candidate']:
            result=r[arm];out=result['code'];assert hashlib.sha256(out.encode()).hexdigest()==result['sha256']
            direct=expected_line(code,line,sites,arm=='candidate')
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',SyntaxWarning);after=ast.parse(out);compile(out,'<independent>','exec')
                assert result['parse_ok'] and result['compile_ok']
                assert result['ast_equal']==(ast.dump(tree,include_attributes=False)==ast.dump(after,include_attributes=False))
                a=[t for t in tokenize.generate_tokens(io.StringIO(code).readline) if tokenize.tok_name[t.type] not in IGNORED];b=[t for t in tokenize.generate_tokens(io.StringIO(out).readline) if tokenize.tok_name[t.type] not in IGNORED]
                same=[(t.type,t.string) for t in a]==[(t.type,t.string) for t in b];assert result['tokens_equal']==same
                if same:
                    positions={b[i].start[0] for i,t in enumerate(a) if t.start[0]==line}
                    if len(positions)==1:
                        assert positions=={direct};assert result['expected_line']==direct
                        assert result['strict_correct']==(result['label']==direct)
                        assert result['outside_tolerance']==(abs(result['label']-direct)>2)
            except (SyntaxError,tokenize.TokenError,IndentationError,ValueError):assert result['error'] is not None
    assert len(ids)==128*4*3
    selection=json.loads((ROOT/'data/selection.json').read_text())
    assert len(selection['receipts'])==128
    for receipt in selection['receipts']:assert receipt['source'].split('/')[-1] not in receipt['excluded_first5']
    for seal,h in json.loads((ROOT/'seal.json').read_text()).items():assert hashlib.sha256((ROOT/seal).read_bytes()).hexdigest()==h,seal
    report=dict(passed=True,pairs=len(ids),arms_checked=len(ids)*2,independent_line_identity_reconstructions=len(ids)*2,overlap_with_artifact_first5=0,sealed_files=len(json.loads((ROOT/'seal.json').read_text())),scope='Primary actual helper outputs and line/token receipts; secondary separately retained')
    (ROOT/'analysis/check.json').write_text(json.dumps(report,indent=2)+'\n');print(report)

if __name__=='__main__':main()
