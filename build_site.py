"""Project frozen outputs into a compact, source-bound review dataset."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent
cohort=json.loads((R/'data/cohort.json').read_text())
d=json.loads((R/'analysis/primary.json').read_text())
for case in cohort:case['lines']=case['code'].splitlines()
rows=[]
for row in d['rows']:
 r={k:v for k,v in row.items() if k not in ('source','candidate')}
 for arm in ('source','candidate'):r[arm]={k:v for k,v in row[arm].items() if k!='code'}
 rows.append(r)
(R/'site/data.json').write_text(json.dumps({'summary':d['summary'],'cases':cohort,'rows':rows,'strengths':json.loads((R/'analysis/strength-breakdown.json').read_text()),'secondary':json.loads((R/'analysis/secondary.json').read_text())},separators=(',',':'))+'\n')
print('Projected',len(cohort),'programs and',len(rows),'receipts')
