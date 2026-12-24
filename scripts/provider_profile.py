"""Run python scripts/provider_profile.py NH_ProviderInfo.csv data/dashboard
before pinning the dashboard revision. Include providerProfile.json.gz in files.
Use the same CMS Provider Information release as places.json.gz.
"""
import csv, gzip, json, sys, re
from pathlib import Path

def build(src, dest):
    columns = {
        'highPerformingIcon':'High Performing Icon',
        'certifiedBeds':'Number of Certified Beds',
        'averageResidentsPerDay':'Average Number of Residents per Day',
        'firstApproved':'Date First Approved to Provide Medicare and Medicaid Services',
        'fines':'Number of Fines',
        'fineDollars':'Total Amount of Fines in Dollars',
        'paymentDenials':'Number of Payment Denials'
    }
    with gzip.open(dest/'places.json.gz','rt') as f:
        roster = {row[0] for row in json.load(f)}
    rows = {}
    dates = set()
    norm = lambda s: re.sub('[^a-z0-9]','',s.lower())
    with open(src,encoding='utf-8-sig',errors='replace',newline='') as f:
        for record in csv.DictReader(f):
            r = {norm(k):v.strip() for k,v in record.items()}
            ccn = r['cmscertificationnumberccn']
            dates.add(r['processingdate'])
            values = [r[norm(key)] or None for key in columns.values()]
            if not ccn or ccn in rows or values[0] not in ('Y','N',None):
                raise ValueError(ccn)
            for i in (1,2,4,5,6):
                if values[i] is not None:
                    values[i] = (float if i in (2,5) else int)(values[i])
            rows[ccn] = values
    if not rows or set(rows)!=roster or len(dates)!=1 or '' in dates:
        raise ValueError('Check provider roster and processing date')
    result = dict(processed=dates.pop(),columns=list(columns),byCCN=rows)
    payload = json.dumps(result,separators=(',',':'),allow_nan=False).encode()
    (dest/'providerProfile.json.gz').write_bytes(gzip.compress(payload,mtime=0))

if __name__=='__main__':
    build(sys.argv[1], Path(sys.argv[2]))
