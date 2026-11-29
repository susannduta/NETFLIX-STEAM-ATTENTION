# Data model (Week 3, Section 3)

File: `streamlined.pbix` | Diagram: `screenshots/week3/W3-01_model_diagram_star_schema.jpg`

## Design

A **star schema with three fact tables** that share one date dimension (a "galaxy" or constellation schema), plus two bridge tables for multi-valued genres.

| Table | Type | Grain (one row per…) | Rows | Key | Built in |
|---|---|---|---|---|---|
| Netflix_Global | Fact | category × rank × week | 9,400 | (Week, Category, Weekly Rank) | Power Query |
| Netflix_Country | Fact | country × category × rank × week | 437,800 | (ISO2, Week, Format, Weekly Rank) | Power Query |
| Steam_Games | Fact | Steam game | 122,538 | AppID | Power Query |
| Dim_Date | Dimension | calendar day, 1 Jan 1997 – 31 Dec 2025 | 10,592 | Date (marked as date table) | DAX |
| Dim_Title | Dimension | Netflix title (normalised name + format) | 10,705 | Title Key | Power Query |
| Dim_Country | Dimension | country/territory | 94 | ISO2 | Power Query |
| Title_Genre | Bridge | Netflix title × IMDb genre | 22,972 | (Title Key, Genre) | DAX |
| Steam_Genre | Bridge | Steam game × genre | 329,101 | (AppID, Genre) | DAX |

## Relationships

| # | From (many) | To (one) | Cardinality | Cross-filter | Why |
|---|---|---|---|---|---|
| 1 | Netflix_Global[Week] | Dim_Date[Date] | *:1 | Single | Time analysis of global viewing |
| 2 | Netflix_Country[Week] | Dim_Date[Date] | *:1 | Single | Time analysis of country charts |
| 3 | Steam_Games[Release date] | Dim_Date[Date] | *:1 | Single | Release trends on the same calendar |
| 4 | Netflix_Country[ISO2] | Dim_Country[ISO2] | *:1 | Single | Country and UN-region slicing |
| 5 | Netflix_Global[Title Key] | Dim_Title[Title Key] | *:1 | Single | Title attributes (genre, rating, language) for global facts |
| 6 | Netflix_Country[Title Key] | Dim_Title[Title Key] | *:1 | Single | Same title attributes for country facts |
| 7 | Title_Genre[Title Key] | Dim_Title[Title Key] | *:1 | **Both** | A Genre slicer must filter titles, then their facts |
| 8 | Steam_Genre[AppID] | Steam_Games[AppID] | *:1 | **Both** | A Genre slicer must filter games |

Relationships 4–6 were auto-detected on load and kept; 1–3, 7 and 8 were created with a TMDL script (`docs/model/relationships.tmdl`).

## Design decisions (for the defence)

- **One shared Dim_Date** lets Netflix weeks and Steam release dates be compared on the same calendar, and enables time intelligence (YoY, YTD, rolling). The table starts in 1997 because the earliest Steam release is 30 Jun 1997; `In Study Period` flags Jul 2021 – Dec 2025.
- **Netflix weeks end on Sunday**, so `Week Ending` maps any date to its Netflix week.
- **Bridge tables instead of a "first genre" column**: IMDb sorts genres alphabetically, so the first genre is not the main one. A bridge counts a title under each of its genres. Bidirectional filtering is limited to the two bridge relationships, so no ambiguous paths exist (Power BI accepted the model with no ambiguity errors).
- **Bridges are DAX calculated tables** (not Power Query) so the 240 MB IMDb extract and 400 MB Steam file are read only once per refresh.
- **Country facts carry no country name**: names live only in Dim_Country (normalisation; saves ~438k text values).
- **Single-direction filters everywhere else** follow the star-schema rule that dimensions filter facts.
- Note on genre totals: because a title can have up to 3 genres, summing a measure across genres double-counts titles; measures by genre are read per genre, and the report states this.

## Validation (DAX query view, Query 2; cross-checked in Python)

| Check | Model result | Python result |
|---|---|---|
| Fact rows without a matching date / country / title | 0 / 0 / 0 | n/a |
| Kenya chart rows via Dim_Country | 4,700 (235 weeks × 20) | 4,700 |
| Africa chart rows via Region | 32,900 (7 countries × 4,700) | 32,900 |
| Hours viewed 2021 / 2022 / 2023 / 2024 / 2025 | 20,289,090,000 / 42,418,810,000 / 35,378,120,000 / 33,368,800,000 / 36,909,100,000 | identical |
| Country chart rows by year | 48,880 / 96,900 / 98,580 / 96,720 / 96,720 | identical |
| Steam releases 2021–2025 | 11,067 / 12,288 / 14,598 / 20,033 / 24,973 | identical |
| Indie games via Steam_Genre bridge | 80,572 | 80,572 |
| Drama titles in the global Top 10 via Title_Genre bridge | 1,413 | — |
