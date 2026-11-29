# Report design (Week 4, Section 5)

File: `streamlined.pbix` | Screenshots: `screenshots/week4/` | Generator: `docs/scripts/build_report_pages.py`

The pages are written as Power BI report (PBIR) JSON by `build_report_pages.py` (reproducible), then reviewed and tuned in Power BI Desktop. A report-level filter keeps `Dim_Date[In Study Period] = True`. Theme: `StreamingTheme.json` (red #E50914, navy #1F3864, grey page #F3F4F6).

| Page | Purpose | Key visuals |
|---|---|---|
| 1 Executive Pulse | Volume, growth, top titles | 3 slicers, 6 cards, monthly line (English vs non-English), category donut, YoY column, top-titles table (drill-through) |
| 2 Segment & Geography | Regions, countries, genres | 3 slicers, region/country/genre bars, genre scatter, region→country×format matrix, report-page tooltip |
| 3 Trends & Diagnostics | Mix over time, seasonality, Steam | 3 slicers, quarterly non-English share, month column, Steam combo, Steam genre bar, reach table |
| 4 Decisions & Action | Evidence for D1–D3 | 2 slicers, 4 cards, D1 genre scatter, D2 market bar, D3 price-tier column, text panels |
| Title Details (hidden) | Drill-through on Dim_Title[Show Title] | back button, attributes table, 5 cards, weekly column, rank points by country |
| Genre Tooltip (hidden) | Tooltip page 480×300 | 5 cards |

Interactivity: synced slicers (Year, Format, Region), cross-filtering, drill-through keeping filters, report-page and field tooltips, navigation buttons.
Backup of the pre-pages file: `Streaming/streamlined_backup_before_pages.pbix`.
