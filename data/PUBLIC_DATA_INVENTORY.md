# Independent SNF public data foundation

Inventory date: 2026-12-23. Repository tree reviewed: e7817c2dd7c510adf6846946b51244b10e6814eb (151 files, 142 gzip extracts). This is a source/structure inventory, not a full content or Git-history audit.

## Existing repository sources

The existing cms-sources.json identifies provider information, MDS QMs, Medicare claims QMs, QRP provider and national outcomes, FY2027 VBP facility and aggregate results, penalties, ownership, health and fire deficiencies, survey dates and summaries, tag definitions, state inspection thresholds, state/national averages, and reporting intervals. SFF has a separate public CMS extract. DASHBOARD.md documents monthly history from January 2019, but coverage varies by dataset and facility. Do not assume every series has the same history.

## Added historical QRP determinations

| Fiscal year | Compliant | Noncompliant | Excluded | Total |
|---|---:|---:|---:|---:|
| 2024 | 14,739 | 298 | 753 | 15,790 |
| 2025 | 13,793 | 1,009 | 846 | 15,648 |
| 2026 | 12,396 | 2,285 | 778 | 15,459 |

Source PDFs were downloaded from official CMS links on its reconsideration page and archives page. Each status.json includes source URLs, PDF SHA-256 checksums, and source counts. These are facility-year determinations, including swing beds, not resident-level records. Fiscal years are payment years.

Join by six-character CCN. Preserve leading zeros. Status arrays are mutually exclusive within each fiscal year. swing_bed_ccns identifies swing beds. excluded_reasons maps CCN to [has_termination_date, excluded_for_no_medicare_data]. An absent CCN means unknown. An excluded provider must not be labeled noncompliant. Do not infer noncompliance causes from the lists.

Run `python3 scripts/build_qrp_history.py --year 2024` (also 2025 and 2026). Requires Python 3.10+ and Poppler pdftotext. The script downloads original PDFs when absent, creates full provider extracts locally and compact status.json for the application, and rejects conflicting CCNs, unparsed provider lines, missing states/reasons, and wrong reporting years. Source names/cities can have collapsed PDF spacing; the full extract retains name_city_text without guessing a name/city boundary. Use public provider information for display names.

The current importer uses the explicitly verified historical source URLs. It does not discover future years or run on a schedule. For a revised PDF, stage it in a fresh directory, validate it, and compare before replacing an existing release.

## Remaining imports

| Dataset | Purpose | Status |
|---|---|---|
| Historical VBP facility and aggregate results | Payment adjustment history and measure results | Pending; FY2027 source already listed |
| Daily PBJ nurse staffing and census | Daily HPRD, weekends, employee/contract hours | Pending |
| Medicare PAC utilization and payments | Medicare volume, payments, beneficiary characteristics | Pending |
| SNF cost reports | Historical financial and utilization comparisons | Pending |
| CMS chain performance | Official chain benchmarks | Pending |
| PECOS ownership and ownership changes | Detailed relationships and acquisition dates | Pending |
| PBJ employee detail/non-nurse hours | Optional deeper workforce analysis | Later |
| Versioned Five-Star and QRP specifications | Simulation rules, minimum denominators and reporting windows | Pending |

## Interpretation

QRP compliance determinations are separate from QRP outcome results and MSPB. A QRP failure reduces the annual payment update by two percentage points; do not calculate it as a flat two percent of all facility revenue. VBP uses the published payment multiplier. Missing or suppressed results must remain distinguishable from zero.

Use public CMS sources only. Keep private employer rosters, operational data, internal code and branding outside this project. Do not modify the existing dashboard extracts or their consumers while adding these new sources.
