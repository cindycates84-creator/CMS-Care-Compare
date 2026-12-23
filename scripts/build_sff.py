"""Rebuild data/sff.json from CMS PDF, Inspection Dates and Provider Information."""
import csv, json, re, sys, subprocess, datetime, collections, pathlib
import tempfile, urllib.request, shutil

dist = pathlib.Path(__file__).resolve().parents[1] / 'data'
catalog = {item['id']:item for item in json.loads((dist/'cms-sources.json').read_text())}
url = sys.argv[1]
if not re.fullmatch(r'https://www.cms.gov/files/document/[a-zA-Z0-9.-]+\.pdf',url):
    raise ValueError('Provide the CMS posting PDF URL')
tmp = tempfile.TemporaryDirectory()
def get(source, name):
    if not source.startswith(('https://www.cms.gov/', 'https://data.cms.gov/')):
        raise ValueError('Expected a CMS URL')
    dest = pathlib.Path(tmp.name)/name
    with urllib.request.urlopen(source,timeout=180) as response, dest.open('wb') as out:
        shutil.copyfileobj(response,out)
    return dest

if len(sys.argv)==5:
    pdf,dates,provider=sys.argv[2:]
elif len(sys.argv)==2:
    pdf=get(url,'posting.pdf')
    dates=get(catalog['svdt-c123']['url'],'dates.csv')
    provider=get(catalog['4pq5-n9py']['url'],'provider.csv')
else:
    raise SystemExit('Usage: build_sff.py PDF_URL [PDF DATES_CSV PROVIDER_CSV]')
if not __debug__:
    raise ValueError('Run without -O to enforce validation')
with open(provider,encoding='utf-8-sig',errors='replace') as file:
    names={r['CMS Certification Number (CCN)']:r['Provider Name'] for r in csv.DictReader(file)}
assert len(names)>12000
text=subprocess.check_output(['pdftotext','-layout',pdf,'-']).decode()
stamp=datetime.datetime.strptime(re.search(r'Updated (\w+ \d+, \d{4})',text)[1],'%B %d, %Y').date().isoformat()
survey=collections.defaultdict(set)
for r in csv.DictReader(open(dates,encoding='utf-8-sig',errors='replace')):
 if r['Type of Survey']=='Health Standard' and r['Survey Date']:survey[r['CMS Certification Number (CCN)']].add(datetime.date.fromisoformat(r['Survey Date']).isoformat())
assert len(survey)>12000
rows=[]
for pg,page in enumerate(text.split('\f'),1):
 m=re.search(r'Table ([ABCD]):',page)
 if not m:continue
 k=m[1]
 for line in page.splitlines():
  if not re.match(r'^\s*[0-9A-Z]{6}\s',line):continue
  x=re.match(r'^\s*([0-9A-Z]{6})\s+(.+?)\s+([A-Z]{2})\s+\d{5}\s+\d{3}-\d{3}-\d{4}\s+(?:(\d+/\d+/\d{4})\s+)?(?:(Not Met|Met)\s+)?(\d+)\s*$',line,re.I)
  assert x,line
  id,body,state,date,result,n=x.groups()
  assert (k!='A' or bool(result)==bool(date)) and (k not in 'BC' or date) and (k!='D' or not date),line
  rows.append(dict(id=id,name=names.get(id,re.split('  +',body)[0]),state=state,k=k,date=datetime.datetime.strptime(date,'%m/%d/%Y').date().isoformat() if date else '',result=result or '',months=int(n),history=sorted(survey[id],reverse=True),pg=pg))
print(collections.Counter(r['k'] for r in rows))
assert len(rows)==len(re.findall(r'\d{3}-\d{3}-\d{4}',text)) and len(set((r['id'],r['k']) for r in rows))==len(rows)>500
assert set(r['k'] for r in rows)==set('ABCD')
payload=dict(rows=rows,stamp=stamp,url=url,sources={key:catalog[key] for key in ('svdt-c123','4pq5-n9py')})
stage=dist/'sff.tmp'
stage.write_text(json.dumps(payload,ensure_ascii=True,indent=None,separators=(',',':')),encoding='utf-8')
stage.replace(dist/'sff.json')
