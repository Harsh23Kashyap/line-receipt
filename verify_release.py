"""Reproduce saved science in an isolated temporary directory."""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
    for name,h in json.loads((ROOT/'seal.json').read_text()).items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
    with tempfile.TemporaryDirectory(prefix='line-receipt-') as td:
        dest=Path(td)
        for name in ['PROTOCOL.md','requirements.txt','build_cohort.py','study.py','repair.py','source_loader.py','check.py','check_secondary.py','seal.json']:
            shutil.copy2(ROOT/name,dest/name)
        for name in ['data','upstream']:shutil.copytree(ROOT/name,dest/name)
        (dest/'analysis').mkdir()
        for script in ['study.py','check.py','check_secondary.py']:
            subprocess.run([sys.executable,script],cwd=dest,check=True)
        for name in ['primary.json','secondary.json']:
            assert (dest/'analysis'/name).read_bytes()==(ROOT/'analysis'/name).read_bytes(),name
    print('Isolated reproduction passed; both saved scientific outputs are byte-identical; all 13 seals unchanged.')
if __name__=='__main__':main()
