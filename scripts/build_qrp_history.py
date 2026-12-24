"""Download and validate CMS's published QRP APU lists. Requires pdftotext."""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = 'https://www.cms.gov/files/document/pac-snf-fy2026-apu-'
SOURCES = {s: BASE + s + '.pdf' for s in ('compliant', 'non-compliant', 'excluded')}

def build(year=2026):
    sources_for_year = SOURCES if year == 2026 else {s: "https://www.cms.gov/files/document/pac-snf-fy" + str(year) + "-" + s + ("-apu-20231121.pdf" if year == 2024 else "-apu-1.pdf") for s in SOURCES}
    target = ROOT / ('data/public-history/qrp/FY' + str(year))
    target.mkdir(parents=True, exist_ok=True)
    records, sources, seen = [], [], set()
    for status, url in sources_for_year.items():
        pdf = target / (status + '.pdf')
        if not pdf.exists():
            body = urllib.request.urlopen(url, timeout=60).read()
            if not body.startswith(b'%PDF'):
                raise ValueError('Expected PDF: ' + url)
            pdf.write_bytes(body)
        body = pdf.read_bytes()
        run = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], check=True, capture_output=True, text=True)
        text = run.stdout
        if not re.search(r'FY\s*' + str(year), text):
            raise ValueError('Unexpected reporting year: ' + url)
        count = 0
        for page_number, page in enumerate(text.split('\f'), 1):
            for line in page.splitlines():
                match = re.match(r'^\s*([A-Z0-9]{6})\s+(Swing Bed|Stand Alone)\s+(.+?)\s*$', line)
                if not match:
                    if re.match(r'^\s*\d{6}\b', line):
                        raise ValueError('Unparsed provider row: ' + line)
                    continue
                ccn, kind, detail = match.groups()
                if ccn in seen:
                    raise ValueError('Duplicate or conflicting CCN: ' + ccn)
                seen.add(ccn)
                if status == 'excluded':
                    tail = re.search(r'\s+([A-Z]{2})\s+(Yes|No)\s+(Yes|No)$', detail)
                else:
                    tail = re.search(r'([A-Z]{2})$', detail)
                if not tail:
                    raise ValueError('Missing state/reason: ' + line)
                name_city = re.split(r'\s{2,}', detail[:tail.start()].strip())
                row = dict(ccn=ccn, facility_type=kind, name_city_text=detail[:tail.start()].strip(), state=tail[1], status=status, fiscal_year=year, source_page=page_number)
                if status == 'excluded':
                    row.update(has_termination_date=tail[2]=='Yes', excluded_for_no_medicare_data=tail[3]=='Yes')
                records.append(row)
                count += 1
        if not count:
            raise ValueError('No providers: ' + url)
        sources.append(dict(status=status, url=url, sha256=hashlib.sha256(body).hexdigest(), providers=count))
    result = dict(schema_version=1, fiscal_year=year, source_page='https://www.cms.gov/medicare/quality/snf-quality-reporting-program/reconsideration-and-exception-extension', sources=sources, notes=['Published CMS APU determination lists; no underlying cause inferred.', 'Excluded is a separate status, not noncompliant.', 'An unlisted CCN is unknown, not compliant.', 'These lists include swing beds; retain facility_type when filtering.', 'QRP noncompliance reduces the annual payment update by two percentage points; this is not a flat two percent reduction to all revenue.'], rows=sorted(records, key=lambda x:x['ccn']))
    (target/'providers.json').write_text(json.dumps(result, separators=(',', ':'))+'\n')
    compact = {k:v for k,v in result.items() if k != 'rows'}
    compact['ccns_by_status'] = {s:[r['ccn'] for r in records if r['status']==s] for s in SOURCES}
    compact['swing_bed_ccns'] = [r['ccn'] for r in records if r['facility_type']=='Swing Bed']
    compact['excluded_reasons'] = {r['ccn']:[r['has_termination_date'],r['excluded_for_no_medicare_data']] for r in records if r['status']=='excluded'}
    (target/'status.json').write_text(json.dumps(compact,separators=(',', ':'))+'\n')
    print(json.dumps(dict(fiscal_year=year,total=len(records), counts=dict(collections.Counter(r['status'] for r in records)), facility_types=dict(collections.Counter(r['facility_type'] for r in records)))))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, choices=[2024,2025,2026], default=2026)
    build(parser.parse_args().year)
