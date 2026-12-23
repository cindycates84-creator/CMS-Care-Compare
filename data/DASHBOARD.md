# National Care Compare data

Use [the release manifest](dashboard.json) to locate a consistent version of the national data. Read its revision and fetch files from the same commit under data/dashboard. The files are gzip-compressed UTF-8 JSON. The [CMS catalog](cms-sources.json) provides public source URLs and publication dates. [Special Focus Facilities](sff.json) is maintained independently.

The November 2026 processing release was published December 2, 2026. The history includes 86 processing months starting in January 2019. Reporting windows vary by measure. A release date is not a new observation for every measure.

- places defines the ordered six-character CCNs for the national arrays. Preserve leading zeros.
- scores, history, measures, periods, screens, claims and staff support quality, ratings, staffing and claims comparisons. Staff is a separate reporting series.
- state-XX contains facility inputs, survey citations and individual quarters. health, surveyAtlas, tagdefs and surveyRelease provide survey detail and release context.
- profile-N contains full records grouped by the integer quotient of the zero-based provider index and profileSize. Within each source the first row is followed by the variable column indexes and replacement values for subsequent rows. lookup contains the column names and reference tables.
- timeline-YYYY contains monthly changes from archived provider information and quality measures. Start fresh each year. Each month contains updates by CCN and removed CCNs. An array replaces the row, an object updates individual indexes. historyPeriods gives the corresponding releases and reporting windows.
- surveys-N contains historical survey events by CCN. Combine all parts. Historic coverage varies by facility. Use the date of inspection for analysis.
- ownership, stateHistory and cuts support public ownership comparisons and state thresholds. audit contains the CMS reporting flags and availability history.

Use the [CMS nursing home archive](https://data.cms.gov/provider-data/archived-data/nursing-homes) for original reports. These extracts support dashboard analysis and do not represent an official CMS rating determination.
