# What Drives Audience Attention?
**Content performance and audience trends across streaming (Netflix) and PC gaming (Steam), July 2021 – December 2025**

DSA 3050A Business Intelligence & Data Visualization, Group Project (Theme 12: Streaming, Creator Economy and Digital Media Trends)

| Member | Student ID |
|---|---|
| Susan Wanjiru | 673011 |
| Olive Mwizerwa | 672200 |

![Executive Pulse](screenshots/week4/W4-01_executive_pulse.jpg)

## Problem
A content strategy and acquisition team needs an evidence-based view of which content categories, languages, regions and release windows drive audience attention, so it can decide **what to license (D1), where to localise (D2) and when to release (D3)**. Steam games give a comparison from the gaming creator economy (Q6).

| # | Question |
|---|---|
| Q1 | Which categories (English vs non-English, film vs TV) drive hours viewed, and how has each share changed? |
| Q2 | Which genres stay longest in the Top 10? |
| Q3 | Which countries chart the widest range of titles, and where is non-English content gaining ground? |
| Q4 | Are there seasonal peaks that should inform release timing? |
| Q5 | Is IMDb rating associated with viewing and reach? (association only) |
| Q6 | Which Steam genres and price tiers are growing in releases and engagement? |

**KPIs:** Total Hours Viewed · Avg Weeks in Top 10 · Country Reach · Non-English Share (of hours and of chart entries) · Avg IMDb Rating · Steam Positive Review Ratio · YoY Growth %.

## Data sources (accessed 28 Nov 2026)
| Dataset | Publisher | Link | Raw rows |
|---|---|---|---|
| Netflix Top 10, global | Netflix Tudum | https://www.netflix.com/tudum/top10/data/all-weeks-global.tsv | 11,240 |
| Netflix Top 10, by country | Netflix Tudum | https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv | 523,360 |
| Netflix Movies and TV Shows | Shivam Bansal (Kaggle) | https://www.kaggle.com/datasets/shivamb/netflix-shows | 8,807 |
| Steam Games Dataset | Fronkon Games (Kaggle) | https://www.kaggle.com/datasets/fronkongames/steam-games-dataset | 125,855 |
| IMDb title.basics, title.ratings | IMDb Non-Commercial Datasets | https://datasets.imdbws.com/ | 12,979,994 / 1,734,008 |
| UN M49 regions | UN Statistics Division | https://unstats.un.org/unsd/methodology/m49/ | reference |

*Information courtesy of IMDb (https://www.imdb.com). Used with permission.*

Raw data are **not** committed: the files exceed GitHub's limits, and IMDb data may not be redistributed. All data are public and aggregated; there is no personal data.

## Methodology
1. **Week 1 – Audit:** proposal, data dictionary, Python profile of every file (`docs/profile_datasets.py`, `docs/data_profile.json`).
2. **Week 2 – Power Query:** 47 logged transformations with reasons and before/after row counts (`docs/transformation_log.md`, `docs/powerquery/*.m`), and a QA query (`docs/qa_summary.md`).
3. **Week 3 – Model and DAX:** star (constellation) schema of 3 facts, 3 dimensions and 2 genre bridges, with a marked date table (`docs/data_model.md`, `docs/model/`). 29 measures (`docs/dax_catalogue.md`), all checked against Python (`docs/scripts/validate_measures.py`).
4. **Week 4 – Report:** 4 pages plus drill-through and tooltip pages, 51 visuals, a custom theme, synced slicers (`docs/report_design.md`; pages are generated reproducibly by `docs/scripts/build_report_pages.py`).
5. **Week 5 – Decisions:** findings, recommendations, limitations and testing (`docs/findings_and_recommendations.md`).

## Reproduce
1. Download the files above into `Streaming/` using the folders `Netflix dataset/`, `Games dataset/` and `IMDb/` (unzip the IMDb `.tsv.gz` files).
2. Run `python docs/scripts/extract_imdb_no_episodes.py "Streaming/IMDb"` (removes TV-episode rows only; transformation log T00).
3. Open `powerbi/streamlined.pbix`. In Power Query, set the `pDataFolder` parameter to your `Streaming` folder, then select **Refresh** (about 10 minutes).

## Project showcase app
An interactive web page that walks through the whole project: overview, the 47 cleaning steps (searchable), a clickable star-schema model, all 29 DAX measures with their Python checks, the dashboard gallery, findings and recommendations.

- Open `app/index.html` in any browser, or
- view it online with GitHub Pages: **Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)` → Save**, then open `https://<your-username>.github.io/<repository-name>/app/`.

## Dashboard
| Page | Purpose |
|---|---|
| Executive Pulse | KPIs, monthly trend (English vs non-English), category mix, YoY, top titles |
| Segment & Geography | Non-English and local-only share by region and country, genres, rating vs staying power |
| Trends & Diagnostics | Quarterly mix, seasonality, Steam releases, genres and price tiers |
| Decisions & Action | Evidence and recommendations for D1 content mix, D2 localisation, D3 release calendar |
| Title Details (hidden) | Drill-through for any title |

Screenshots: `screenshots/week1` … `screenshots/week5`.

## Key findings
1. Viewing peaked at 42.4bn hours in 2022, fell 16.6% and 5.7%, then recovered 10.6% to 36.9bn in 2025.
2. TV is 70% of hours. Non-English TV rose from 23.4% to 30.7% of hours (2022–2025), while English TV fell from 47.5% to 40.4%.
3. Animation (3.58 weeks), Fantasy (3.40) and Romance (3.27) stay longest in the Top 10; documentaries leave fastest (1.87).
4. The non-English share of chart slots rose in 70 of 93 markets (India +19.3 pp), but fell in Latin America (Americas −3.6 pp). Local-only titles hold 50% of slots in Japan.
5. Average weekly hours peak in January (838m), December and October, and dip in August (627m) and April.
6. Titles rated 8.0+ average 165m hours each against 32m below 6.0, but rating is unrelated to country reach (r = 0.03).
7. Steam releases doubled (12,288 → 24,973) with sentiment steady at 85% positive. Free games are 72.8% positive, against 83–86% for paid tiers.

## Recommendations
- **R1 (D1):** favour series rated 7.0+ in Drama, Fantasy, Romance and Crime.
- **R2 (D1):** keep non-English TV as a core pillar and grow non-English films.
- **R3 (D2):** expand dubbing and local titles in South Asia and Africa; fund local originals in Japan and Korea.
- **R4 (D2):** in Latin America, dub English-language hits into Spanish and Portuguese.
- **R5 (D3):** launch flagships in October, December and January; use April–August for catalogue titles.
- **R6 (Q6):** advise game partners to price in paid tiers ($5–29.99).

## Limitations
Top 10 data only (survivorship); 2021 is half a year; views exist only from June 2023; "Non-English" is Netflix's label; IMDb match covers 82.7% of titles (94.5% of hours); genres overlap; Russia left in March 2022; Steam is a snapshot (current prices, cumulative reviews, banded owners). Findings are associations, not causes.

## Repository layout
```
powerbi/        streamlined.pbix (final Power BI file)
app/            interactive project showcase (index.html + img/)
docs/           final report (.docx/.pdf), weekly reports, proposal, data dictionary, transformation log,
                QA summary, data model, DAX catalogue, findings, contribution record, defence notes
docs/powerquery Power Query M for every query
docs/model      relationships (TMDL), calculated tables (DAX), measures (TMDL)
docs/scripts    profiling, IMDb pre-extract, measure validation, report-page generator
screenshots/    week1 … week5 evidence
datasets/       Games dataset, IMDb, Netflix dataset
```

## Contributors
See `docs/contribution_record.docx`.

| Member | ID | Role / main tasks |
|---|---|---|
| Susan Wanjiru | 673011 | Data profiling, TDL and DAX Measures |
| Olive Mwizerwa | 672200 | Dashboard, Documentation and Presentation |
