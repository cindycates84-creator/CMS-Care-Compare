"""Convert successfully imported PBJ quarter summaries to compact table JSON."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'data/public-history'
out=root/'pbj-quarterly'
out.mkdir(exist_ok=True)
for p in (root/'pbj').glob('*.json'):
 d=json.loads(p.read_text());records=d['providers'];keys=sorted(set(k for a in records.values() for k in a['hours']))
 columns=['ccn','days','census_sum','weekend_days','weekend_census_sum']+keys+['WEEKEND_'+k for k in keys]
 rows=[]
 for c,a in sorted(records.items()):
  assert len(c)==6 and 0<a['days']<=92 and 0<=a['weekend_days']<=a['days']
  rows.append([c,a['days'],a['census_sum'],a['weekend_days'],a['weekend_census_sum']]+[round(a['hours'].get(k,0),4) for k in keys]+[round(a['weekend_hours'].get(k,0),4) for k in keys])
 source=d['source'];source['coverage_warning']=len(records)<10000
 (out/p.name).write_text(json.dumps({'source':source,'columns':columns,'rows':rows},separators=(',',':')))
 print(p.name,len(rows))
