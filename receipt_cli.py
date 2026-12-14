"""Inspect a local comment mutation without executing its program body."""
import argparse,json
from pathlib import Path
from repair import insert_comments
from study import receipt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path,help='JSON with code and line fields')
    parser.add_argument('--strength',type=int,choices=[1,2,4,8],default=4)
    parser.add_argument('--seed',type=int,default=11)
    args=parser.parse_args();data=json.loads(args.input.read_text())
    if not isinstance(data.get('code'),str) or type(data.get('line')) is not int:
        parser.error('Input requires a code string and integer line')
    if not 1<=data['line']<=len(data['code'].splitlines()):
        parser.error('line must refer to an existing input line')
    comments=[f'# receipt audit comment {i+1}' for i in range(args.strength)]
    code,label,sites=insert_comments(data['code'],data['line'],args.strength,comments,args.seed)
    result=receipt(data['code'],data['line'],code,label)
    print(json.dumps({'scope':'Comment-only static receipt; no program execution or model inference','sites':sites,'proposed_code':code,'receipt':result},indent=2))
    return 0 if result['strict_correct'] and result['ast_equal'] and result['compile_ok'] else 2

if __name__=='__main__':raise SystemExit(main())
