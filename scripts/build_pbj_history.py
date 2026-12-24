import json,urllib.request,csv,io,pathlib,datetime,hashlib,concurrent.futures
root=pathlib.Path(__file__).resolve().parents[1]/'data/public-history';sources=json.loads((root/'pbj-sources.json').read_text());manifest=[]
def run(s):
 period=s['period'][0];start=period['startDate'];p=root/'pbj'/(start+'.json');p.parent.mkdir(exist_ok=True)
 if p.exists():return json.loads(p.read_text())['source']
 response=urllib.request.urlopen(s['url'],timeout=180);reader=csv.DictReader(io.TextIOWrapper(response,encoding='cp1252'));agg={};n=0
 for r in reader:
  r={k.removeprefix('ï»¿').upper():v for k,v in r.items()};ccn=r['PROVNUM'];assert len(ccn)==6
  day=r['WORKDATE'];dt=datetime.datetime.fromisoformat(day[:10]) if '-' in day else datetime.datetime.strptime(day[:8],'%Y%m%d')
  assert start<=dt.strftime('%Y-%m-%d')<=period['endDate']
  a=agg.setdefault(ccn,{'days':0,'census_sum':0.,'weekend_days':0,'weekend_census_sum':0.,'hours':{},'weekend_hours':{}});a['days']+=1;n+=1
  census=float(r.get('MDScensus'.upper(),0) or 0);a['census_sum']+=census;weekend=dt.weekday()>=5
  if weekend:a['weekend_days']+=1;a['weekend_census_sum']+=census
  for k,v in r.items():
   if k.startswith('HRS_'):
    value=float(v) if v and v.upper() not in ['NULL','NA'] else 0.;a['hours'][k]=a['hours'].get(k,0)+value
    if weekend:a['weekend_hours'][k]=a['weekend_hours'].get(k,0)+value
 source={**s,'rows':n,'facilities':len(agg),'output':str(p.relative_to(root))}
 p.write_text(json.dumps({'source':source,'note':'Quarterly sums of published daily values. HPRD is hours divided by census_sum; no CMS case-mix adjustment applied. Missing dates are not imputed.','providers':agg},separators=(',',':')));print(start,n,len(agg),flush=True);return source
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for s in ex.map(run,sources):manifest.append(s)
(root/'pbj-import.json').write_text(json.dumps(manifest,indent=2));print('PBJ_DONE',flush=True)
