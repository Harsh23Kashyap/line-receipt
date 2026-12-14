"""Select metadata-hash-ranked unused inputs before executing transformations."""
import ast,hashlib,io,json,tokenize
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'sources/artifact/artifact'
FAULTS=['BooleanLogic','MisplacedReturn','OffByOne','OperatorSwap']
SKIP={tokenize.ENCODING,tokenize.COMMENT,tokenize.NL,tokenize.NEWLINE,tokenize.INDENT,tokenize.DEDENT,tokenize.ENDMARKER}

def tokens(code):return [t for t in tokenize.generate_tokens(io.StringIO(code).readline) if t.type not in SKIP]

def main():
 selected=[];receipts=[];excluded=[];secondary=[]
 for fault in FAULTS:
  known={p.name for p in (SOURCE/f'first5_{fault}').glob('*.json')}
  folder=SOURCE/f'python_buggy_dataset_{fault}'
  candidates=sorted([p for p in folder.glob('*.json') if p.name not in known],key=lambda p:hashlib.sha256(f'receipt-audit-v1/{fault}/{p.name}'.encode()).hexdigest())
  count=0
  for p in candidates:
   x=json.loads(p.read_text());code=x.get('buggy_code');line=x.get('line_no');reason=None
   if not isinstance(code,str) or type(line)!=int:reason='missing_or_wrong_fields'
   else:
    code=code.strip()
    try:
     ast.parse(code)
     if not 1<=line<=len(code.splitlines()) or not any(t.start[0]==line for t in tokens(code)):reason='labeled_line_without_significant_token'
    except (SyntaxError,tokenize.TokenError,IndentationError):reason='parse_or_tokenization_failure'
   if reason:excluded.append(dict(fault=fault,path=p.name,reason=reason));continue
   row=dict(id=f'{fault}/{p.name}',fault=fault,filename=p.name,instruction=x.get('instruction',''),code=code,line=line)
   selected.append(row);receipts.append(dict(id=row['id'],source=str(p.relative_to(SOURCE)),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),original_code_sha256=hashlib.sha256(code.encode()).hexdigest(),excluded_first5=sorted(known)));count+=1
   if count==32:break
  assert count==32
  for strength in [1,4]:
   variant=SOURCE/(f'spm_{fault}' if strength==1 else f'spm_{fault}_strength4')
   for p in sorted((variant/'commented').glob('*.json')):
    x=json.loads(p.read_text())
    if 'buggy_code' not in x:continue
    original=SOURCE/f'first5_{fault}'/p.name;assert original.exists(),p
    base=json.loads(original.read_text())
    secondary.append(dict(id=f'{fault}/strength{strength}/{p.name}',fault=fault,strength=strength,original=base,changed=x,original_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),changed_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 assert len(selected)==128 and len(secondary)==40
 for name,body in [('cohort.json',selected),('selection.json',dict(receipts=receipts,structural_exclusions=excluded)),('pregenerated.json',secondary)]:
  (ROOT/'data'/name).write_text(json.dumps(body,indent=2)+'\n')
 print('Selected128unusedcases,40pregeneratedpairs; no transformation or outcomes computed')

if __name__=='__main__':main()
