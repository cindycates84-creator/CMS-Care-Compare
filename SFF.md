# Special Focus Facilities

Read [the national JSON](https://raw.githubusercontent.com/cindycates84-creator/CMS-Care-Compare/main/data/sff.json) without credentials. The root contains the CMS posting date in stamp, the PDF link in url, the two Care Compare source records in sources and a rows array. Use the PDF update date even if the filename refers to a different month.

| Field | Meaning |
|---|---|
| id | Six-character CMS certification number. Preserve letters and leading zeros. |
| name, state | Public facility name and state |
| k | A current SFF, D candidate, B graduate, C participation ended |
| months | CMS duration on the relevant list |
| result | Table A Met or Not Met. Blank on A means awaiting survey. Not applicable on other tables. |
| date | A report inspection date, B graduation date, C termination date, D blank |
| history | Health Standard dates from CMS Inspection Dates, newest first. These may predate designation. |
| pg | Physical page number in the PDF |

Keep A and D in the active view. Use the pair (id, k) as the row key within a release. A previous graduate may reappear as a candidate. Join any private roster locally on id. Never send roster data to the public endpoint.

## Refresh

Use Python 3.10+ and Poppler pdftotext on PATH. Update data/cms-sources.json with the latest public CMS release metadata for Inspection Dates and Provider Information. Supply the current official CMS SFF posting URL.

```sh
python3 scripts/build_sff.py "$PDF_URL"
```

For downloaded sources, append the local PDF, Inspection Dates CSV and Provider Information CSV paths in that order. Compare the four counts and sample results to the PDF before committing. Inspect any validation failure for a source layout change. Keep the last verified release available until the new extract passes. This script does not schedule itself.

## Browser integration

```js
const response = await fetch("https://raw.githubusercontent.com/cindycates84-creator/CMS-Care-Compare/main/data/sff.json", {credentials: "omit"});
if (!response.ok) throw new Error("CMS data request failed");
const {stamp, url, rows} = await response.json();
const current = rows.filter(row => ["A", "D"].includes(row.k));
```

Render names as plain text. A site administrator may need to permit the host in the destination site's network policy.
