"""Check supplied comment variants using structural AST-node correspondence."""
import ast,json,warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
    pairs=json.loads((ROOT/'data/pregenerated.json').read_text());saved={r['id']:r for r in json.loads((ROOT/'analysis/secondary.json').read_text())};checked=0;anchors=0;counts={}
    for pair in pairs:
        result=saved[pair['id']]
        for mode in ['raw','stripped']:
            a=pair['original']['buggy_code'];b=pair['changed']['buggy_code']
            if mode=='stripped':a=a.strip();b=b.strip()
            receipt=result[mode];counts.setdefault(mode,dict(pairs=0,syntax_failures=0,ast_changes=0,token_changed_or_unverified=0,strict_errors=0,beyond_two=0))
            c=counts[mode];c['pairs']+=1;c['syntax_failures']+=int(not receipt['compile_ok']);c['ast_changes']+=int(receipt['compile_ok'] and not receipt['ast_equal']);c['token_changed_or_unverified']+=int(receipt['expected_line'] is None);c['strict_errors']+=int(receipt['strict_correct'] is False);c['beyond_two']+=int(receipt['outside_tolerance'] is True)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',SyntaxWarning);first=ast.parse(a);second=ast.parse(b);compile(b,'<independent-secondary>','exec')
                same=ast.dump(first,include_attributes=False)==ast.dump(second,include_attributes=False);assert same==receipt['ast_equal'] and receipt['parse_ok'] and receipt['compile_ok']
                if same:
                    before=list(ast.walk(first));after=list(ast.walk(second));assert len(before)==len(after)
                    found={y.lineno for x,y in zip(before,after) if getattr(x,'lineno',None)==pair['original']['line_no']}
                    if len(found)==1 and receipt['expected_line'] is not None:assert found=={receipt['expected_line']};anchors+=1
            except (SyntaxError,ValueError):assert receipt['error'] is not None
            checked+=1
    assert len(pairs)==40 and checked==80
    report=dict(passed=True,pairs=40,format_checks=checked,independent_AST_line_anchors=anchors,counts=counts,scope='Added post-collection validation; no raw model predictions or paper-wide scoring correction available')
    (ROOT/'analysis/secondary-check.json').write_text(json.dumps(report,indent=2)+'\n');print(report)

if __name__=='__main__':main()
