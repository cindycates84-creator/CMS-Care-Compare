"""Build a national facility overview from one pinned public CMS extract release."""
import concurrent.futures,gzip,json,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
REPO='https://raw.githubusercontent.com/cindycates84-creator/CMS-Care-Compare/'
def read(path,ref='main'):
 b=urllib.request.urlopen(REPO+ref+'/'+path,timeout=90).read()
 return json.loads(gzip.decompress(b) if path.endswith('.gz') else b)
def expand(block,columns):
 if not block:return []
 first,indexes,changes=block
 rows=[first]
 for values in changes:
  row=first.copy()
  for index,value in zip(indexes,values):row[index]=value
  rows.append(row)
 return [dict(zip(columns,row)) for row in rows]
def main():
 manifest=read('data/dashboard.json');ref=manifest['revision'];lookup=read('data/dashboard/lookup.json.gz',ref)[0]
 files=[f for f in manifest['files'] if f.startswith('profile-')]
 def part(f):return read('data/dashboard/'+f,ref)
 sff=read('data/sff.json');statuses={y:read('data/public-history/qrp/FY'+str(y)+'/status.json') for y in [2024,2025,2026]}
 status_index={y:{ccn:status for status,ids in d['ccns_by_status'].items() for ccn in ids} for y,d in statuses.items()}
 fields=['Provider Name','City/Town','State','Chain Name','Number of Certified Beds','Average Number of Residents per Day','Overall Rating','Health Inspection Rating','Staffing Rating','QM Rating','Long-Stay QM Rating','Short-Stay QM Rating','Total Weighted Health Survey Score','Reported Total Nurse Staffing Hours per Resident per Day','Reported RN Staffing Hours per Resident per Day','Total nursing staff turnover','Registered Nurse turnover','Processing Date']
 rows=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
  for group in pool.map(part,files):
   for ccn,sources in group.items():
    provider=expand(sources.get('4pq5'),lookup['4pq5'])[0]
    rows.append({'ccn':ccn,'profile':{k:provider.get(k) for k in fields},'qrp':expand(sources.get('fykj'),lookup['fykj']),'vbp':expand(sources.get('284v'),lookup['284v']),'qrpPaymentStatus':{str(y):index.get(ccn,'unknown') for y,index in status_index.items()},'sff':[r for r in sff['rows'] if r['id']==ccn]})
 assert len(rows)==manifest['providers'] and len({r['ccn'] for r in rows})==len(rows)
 out=ROOT/'data/facility-overview';out.mkdir(exist_ok=True)
 for state in sorted({r['profile']['State'] for r in rows}):
  (out/(state+'.json')).write_text(json.dumps({'revision':ref,'published':manifest['published'],'processed':manifest['processed'],'sffDate':sff.get('stamp'),'rows':[r for r in rows if r['profile']['State']==state]},separators=(',',':')))
 print(json.dumps({'providers':len(rows),'states':len(list(out.glob('*.json'))),'revision':ref}))
if __name__=='__main__':main()
