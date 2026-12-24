# Public historical imports

## VBP

FY2020-FY2027 facility results and national aggregates are imported from the latest available monthly CMS nursing-home archive selected for each archive year. `vbp-import.json` records the ZIP URL, original CSV member, row count and source checksum. Archive publication year and payment fiscal year are different; use the fiscal year in the filename and measure headers.

VBP JSON uses lossless per-column dictionaries: `values[column][rows[row][column]]` returns the original cell. All year-specific fields and footnote texts are retained. Suppressed, blank and zero values are distinct. Never infer an excluded facility's payment adjustment from absence in a file. A VBP multiplier of 0.99 means a 1% reduction relative to the applicable payment base, not a 99% reduction.

## PBJ

`pbj-sources.json` catalogs 38 official daily nurse staffing CSV releases, 2017Q1-2026Q2. Cataloging a source does not mean it has been imported. `pbj-quarterly` contains only successfully processed quarters, with actual source row and provider counts. The source CSVs remain available through the recorded public URLs.

Quarter summaries retain provider-day counts, sums of daily MDS census, nursing hours by reported job and employee/contract category, and separate weekend sums. Raw HPRD is total hours divided by summed census for the corresponding days. These are not the CMS case-mix-adjusted staffing values. Sum census across days; do not divide by average census alone. Do not add total hours to their employee/contract components or add RN total to its constituent RN job types.

Incomplete source coverage, missing dates and reporting exclusions must not be treated as zero staffing. Historical coverage and definitions vary. Public PBJ does not establish actual labor expense. Original daily records must be retrieved separately for staffing calendars; quarterly summaries cannot reconstruct them.

No private employer data or branding is used in these imports.
