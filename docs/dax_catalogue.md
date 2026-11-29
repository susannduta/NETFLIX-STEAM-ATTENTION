# DAX measure catalogue (Week 3, Section 4)

All measures live in the `_Measures` table (display folders 1–4). Script: `docs/model/measures.tmdl`. Validation: DAX query view (Query 3) vs `docs/scripts/validate_measures.py` (Python). Values are for the full study period (Jul 2021 – Dec 2025) unless a date is shown.

| # | Measure | Folder | DAX | Definition / purpose | Format | DAX result | Python check |
|---|---|---|---|---|---|---|---|
| 1 | Total Hours Viewed | 1 Netflix viewing | `SUM ( Netflix_Global[Hours Viewed] )` | KPI 1. Total hours viewed in the global Top 10 (all four categories). Base measure for viewing volume. | `#,0` | 168,363,920,000 | 168,363,920,000 |
| 2 | Total Views | 1 Netflix viewing | `SUM ( Netflix_Global[Views] )` | Total views (hours viewed / runtime). Netflix published views only from 18 Jun 2023, so this is blank before that date. | `#,0` | 25,647,800,000 | 25,647,800,000 |
| 3 | Titles Charted | 1 Netflix viewing | `DISTINCTCOUNT ( Netflix_Global[Title Key] )` | Number of distinct titles (normalised name + format) that appeared in the global Top 10. | `#,0` | 3,010 | 3,010 |
| 4 | Hours per Title | 1 Netflix viewing | `DIVIDE ( [Total Hours Viewed], [Titles Charted] )` | Average hours viewed per charting title (concentration of attention). | `#,0` | 55,934,857 | 55,934,857 |
| 5 | No.1 Weeks | 1 Netflix viewing | `CALCULATE ( COUNTROWS ( Netflix_Global ), Netflix_Global[Weekly Rank] = 1 )` | Number of category-weeks a title held rank 1 in the global Top 10. | `#,0` | 940 | 940 |
| 6 | Non-English Share of Hours | 1 Netflix viewing | `DIVIDE ( CALCULATE ( [Total Hours Viewed], Netflix_Global[Language] = "Non-English" ), CALCULATE ( [Total Hours Viewed], REMOVEFILTERS ( Netflix_Global[Language] ) ) )` | KPI 4. Share of hours from Non-English categories. Denominator ignores only the Language filter, so it respects date, format and genre filters. | `0.0%` | 37.5% | 37.5% |
| 7 | Avg Weeks in Top 10 | 1 Netflix viewing | `AVERAGEX ( VALUES ( Netflix_Global[Title Key] ), CALCULATE ( MAX ( Netflix_Global[Cumulative Weeks in Top 10] ) ) )` | KPI 2. Staying power: average over titles of the highest cumulative weeks in the global Top 10 reached in the current filter context. | `0.00` | 2.77 | 2.77 |
| 8 | Countries Reached | 2 Netflix reach and quality | `DISTINCTCOUNT ( Netflix_Country[ISO2] )` | Number of distinct countries with at least one chart entry in the current context. | `#,0` | 94 | 94 |
| 9 | Avg Country Reach per Title | 2 Netflix reach and quality | `AVERAGEX ( VALUES ( Netflix_Country[Title Key] ), CALCULATE ( DISTINCTCOUNT ( Netflix_Country[ISO2] ) ) )` | KPI 3. Country reach: average number of countries in which each charting title appeared. | `0.0` | 14.07 | 14.07 |
| 10 | Country Chart Entries | 2 Netflix reach and quality | `COUNTROWS ( Netflix_Country )` | Number of country-level Top 10 slots (country x week x category x rank). | `#,0` | 437,800 | 437,800 |
| 11 | Rank Points | 2 Netflix reach and quality | `SUM ( Netflix_Country[Rank Points] )` | Volume-free popularity in countries: rank 1 = 10 points ... rank 10 = 1 point. | `#,0` | 2,407,900 | 2,407,900 |
| 12 | Avg IMDb Rating | 2 Netflix reach and quality | `AVERAGEX ( SUMMARIZE ( Netflix_Global, Dim_Title[Title Key], Dim_Title[IMDb Rating] ), Dim_Title[IMDb Rating] )` | KPI 5. Average IMDb rating of titles that charted globally in the current context (unmatched titles ignored). | `0.00` | 6.42 | 6.42 (6.417) |
| 13 | IMDb Match Rate | 2 Netflix reach and quality | `DIVIDE ( CALCULATE ( COUNTROWS ( Dim_Title ), Dim_Title[IMDb Match] = "Matched" ), COUNTROWS ( Dim_Title ) )` | Share of Netflix titles matched to an IMDb record (data-quality indicator shown in the report). | `0.0%` | 82.7% | 82.7% (8,850/10,705) |
| 14 | Hours Viewed PY | 3 Time intelligence | `CALCULATE ( [Total Hours Viewed], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) )` | Total hours viewed in the same period one year earlier. | `#,0` | 2025: 33,368,800,000 | 33,368,800,000 |
| 15 | Hours Viewed YoY % | 3 Time intelligence | `DIVIDE ( [Total Hours Viewed] - [Hours Viewed PY], [Hours Viewed PY] )` | KPI 7. Year-on-year growth in hours viewed. 2022 vs 2021 is inflated because 2021 covers Jul-Dec only. | `+0.0%;-0.0%;0.0%` | 2023: -16.6%; 2025: +10.6% | -16.6%; +10.6% |
| 16 | Hours Viewed YTD | 3 Time intelligence | `TOTALYTD ( [Total Hours Viewed], Dim_Date[Date] )` | Year-to-date hours viewed. | `#,0` | to 30 Jun 2025: 18,063,000,000 | 18,063,000,000 |
| 17 | Hours Viewed Rolling 4 Weeks | 3 Time intelligence | `CALCULATE ( [Total Hours Viewed], DATESINPERIOD ( Dim_Date[Date], MAX ( Dim_Date[Date] ), -28, DAY ) )` | Hours viewed in the 28 days ending on the last date in context (four Netflix weeks). | `#,0` | to 31 Dec 2025: 3,375,200,000 | 3,375,200,000 |
| 18 | Non-English Share YoY (pp) | 3 Time intelligence | `VAR PriorYearShare = CALCULATE ( [Non-English Share of Hours], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) ) RETURN IF ( NOT ISBLANK ( PriorYearShare ), [Non-English Share of Hours] - PriorYearShare )` | Change in Non-English share versus the same period last year, in percentage points (blank when no prior year). | `+0.0%;-0.0%;0.0%` | 2022: -8.8pp; 2023: +6.7pp; 2021: blank | -8.8pp; +6.7pp |
| 19 | Steam Releases YoY % | 3 Time intelligence | `DIVIDE ( [Steam Games Released] - CALCULATE ( [Steam Games Released], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) ), CALCULATE ( [Steam Games Released], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) ) )` | Year-on-year growth in Steam game releases. | `+0.0%;-0.0%;0.0%` | 2024: +37.2% | +37.2% |
| 20 | Steam Games Released | 4 Steam | `COUNTROWS ( Steam_Games )` | Number of Steam games released (by release date) in the current context. | `#,0` | 122,538 | 122,538 |
| 21 | Steam Positive Review Ratio | 4 Steam | `DIVIDE ( SUM ( Steam_Games[Positive] ), SUM ( Steam_Games[Total Reviews] ) )` | KPI 6. Positive reviews / (positive + negative reviews). | `0.0%` | 86.1% | 86.1% |
| 22 | Steam Estimated Owners | 4 Steam | `SUM ( Steam_Games[Owners (midpoint)] )` | Sum of owner-band midpoints (SteamSpy estimate); indicative scale only. | `#,0` | 10,512,020,000 | 10,512,020,000 |
| 23 | Steam Median Price | 4 Steam | `MEDIAN ( Steam_Games[Price] )` | Median current price in USD (robust to the few very high-priced listings). | `$0.00` | $2.24 | $2.24 |
| 24 | Steam Free-to-Play Share | 4 Steam | `DIVIDE ( CALCULATE ( COUNTROWS ( Steam_Games ), Steam_Games[Price] = 0 ), COUNTROWS ( Steam_Games ) )` | Share of games priced at zero. | `0.0%` | 21.4% | 21.4% |

## Issue found during validation

`Non-English Share YoY (pp)` first returned +41% for 2021, because the missing 2020 value was treated as zero. It was rewritten with a variable and `IF(NOT ISBLANK(...))` so it returns blank when no prior year exists (DAX query view Query 4, model updated).

## Notes for interpretation

- 2021 covers Jul–Dec only, so 2022 YoY (+109%) reflects a half-year base, not real growth.
- `Total Views` exists only from 18 Jun 2023 (Netflix methodology change).
- Genre-level measures count a title under each of its genres; totals across genres are not additive.

## Added in Week 4 (report pages)

| # | Measure | DAX | Format | Purpose |
|---|---|---|---|---|
| 25 | Non-English Entry Share | `DIVIDE ( CALCULATE ( [Country Chart Entries], Dim_Title[Language] = "Non-English" ), [Country Chart Entries] )` | 0.0% | Share of country Top 10 slots held by non-English titles (overall 29%; Asia 37%, Europe 20%) |
| 26 | Local-Only Entry Share | `DIVIDE ( CALCULATE ( [Country Chart Entries], Dim_Title[Language] = "Local charts only" ), [Country Chart Entries] )` | 0.0% | Share of slots held by titles never in the global Top 10 (overall 16%; Japan 50%) |
| 27 | Hours Viewed YoY % (Latest Year) | `VAR LatestYear = MAX ( Dim_Date[Year] ) RETURN CALCULATE ( [Hours Viewed YoY %], Dim_Date[Year] = LatestYear )` | +0.0%;-0.0% | Card-safe YoY: latest selected year vs prior (2025: +10.6%) |

## Added in Week 5 (decision support)

| # | Measure | DAX | Format | Purpose |
|---|---|---|---|---|
| 28 | Avg Weekly Hours | `DIVIDE ( [Total Hours Viewed], DISTINCTCOUNT ( Netflix_Global[Week] ) )` | #,0 | Seasonality corrected for weeks per month (Jan 838,328,333) |
| 29 | Non-English Entry Share Change 2022-25 (pp) | `VAR S2025 = CALCULATE ( [Non-English Entry Share], REMOVEFILTERS ( Dim_Date ), Dim_Date[Year] = 2025 ) VAR S2022 = CALCULATE ( [Non-English Entry Share], REMOVEFILTERS ( Dim_Date ), Dim_Date[Year] = 2022 ) RETURN IF ( NOT ISBLANK ( S2025 ) && NOT ISBLANK ( S2022 ), S2025 - S2022 )` | +0.0% | Where non-English content gains (Asia +7.0pp, Americas −3.6pp) |
