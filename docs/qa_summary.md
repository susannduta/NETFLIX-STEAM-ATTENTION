# QA summary (Week 2)

| Check | Method | Result | Status |
|---|---|---|---|
| Row reconciliation | Power BI loaded rows vs independent Python recount (docs/stepcounts.py) | Global 9,400 = 9,400; Country 437,800 = 437,800; Steam 122,538 = 122,538; Dim_Title 10,705 = 10,705; Dim_Country 94 = 94 | Pass |
| Total hours reconciliation | SUM(Hours Viewed) in DAX vs Python sum | 168,363,920,000 in both | Pass |
| Study window | MIN/MAX of Week in model | 4 Jul 2021 – 28 Dec 2025 (235 weeks) | Pass |
| Grain / duplicates | Duplicates on fact grain; Title Key and AppID uniqueness | 0 duplicate rows; 0 duplicate Title Keys; 0 duplicate AppIDs | Pass |
| Referential integrity | EXCEPT(fact keys, dimension keys) in DAX | 0 orphan ISO2; 0 orphan Title Keys (global and country) | Pass |
| Region mapping | Rows with Region = 'Unassigned' | 0 of 94 | Pass |
| Header repair (Steam) | Genres column contains genres; 0 type-conversion errors | Corrected; 0 rows removed for errors | Pass |
| Missing-value codes | 'N/A' and '\N' replaced before typing | 5,793 + 267,701 'N/A' cells; IMDb '\N' nulls | Pass |
| IMDb match rate | Matched titles / Dim_Title rows; hours share | 8,850 / 10,705 = 82.7%; 94.5% of hours (Python cross-check 8,848) | Accepted (limitation) |
| Refresh | Full Close & Apply on project PC | Completes; all 5 tables loaded; QA query saved in DAX query view | Pass |

## Outliers reviewed

- Netflix weekly hours viewed range from 0.7M to 571.8M. The largest weeks are genuine global hits (Squid Game Season 1, Oct 2021: 571.8M; Squid Game Season 2; Wednesday Season 1) and are kept as signal, not errors.
- Cumulative weeks in the Top 10 reach 32 (global) and 127 (single country) within the study period. These are long-running titles; staying power is measured per title (maximum weeks), not averaged per row.
- Steam price maximum is $999.98 (a handful of software/test listings). Kept in the table but isolated in the '$30 and above' price tier so averages use medians where relevant.
- Steam has 26,197 free games and ~24,600 with '0 - 0' owners (unreleased demos/playtests). Kept; owner-weighted measures naturally give them no weight.
- IMDb ratings span 1.0–10.0; titles with very few votes are less reliable, so the vote count is kept beside the rating for weighting.

## Known limitations

- Title matching: 82.7% of Netflix titles (8,848 of 10,705) matched IMDb, covering 94.5% of global hours viewed; unmatched titles keep 'Unknown' genre.
- Genre bridge tables (one row per title-genre and game-genre) were moved from Power Query to DAX calculated tables (Week 3) so that the large IMDb and Steam files are read only once per refresh.
- The Netflix catalogue (2021) covers only titles available by Sep 2021, so the audience group is 'Not in catalogue' for most newer titles.
- Russia's Netflix data stops in Feb 2022 (market exit) and is flagged in Dim_Country.

## QA DAX query (saved in DAX query view)

```dax
EVALUATE
ROW(
    "Netflix_Global rows", COUNTROWS(Netflix_Global),
    "Netflix_Country rows", COUNTROWS(Netflix_Country),
    "Steam_Games rows", COUNTROWS(Steam_Games),
    "Dim_Country rows", COUNTROWS(Dim_Country),
    "Dim_Title rows", COUNTROWS(Dim_Title),
    "Titles matched to IMDb", CALCULATE(COUNTROWS(Dim_Title), Dim_Title[IMDb Match] = "Matched"),
    "Duplicate Title Keys", COUNTROWS(Dim_Title) - DISTINCTCOUNT(Dim_Title[Title Key]),
    "Orphan ISO2 in facts", COUNTROWS(EXCEPT(VALUES(Netflix_Country[ISO2]), VALUES(Dim_Country[ISO2]))),
    "Orphan Title Keys (global)", COUNTROWS(EXCEPT(VALUES(Netflix_Global[Title Key]), VALUES(Dim_Title[Title Key]))),
    "Orphan Title Keys (country)", COUNTROWS(EXCEPT(VALUES(Netflix_Country[Title Key]), VALUES(Dim_Title[Title Key]))),
    "Duplicate AppIDs", COUNTROWS(Steam_Games) - DISTINCTCOUNT(Steam_Games[AppID]),
    "Total hours viewed", SUM(Netflix_Global[Hours Viewed]),
    "First week", MIN(Netflix_Global[Week]),
    "Last week", MAX(Netflix_Global[Week])
)
```
