# Findings, recommendations and limitations (Week 5, Section 6)

Study period Jul 2021 – Dec 2025. Evidence: DAX query view "Query 8" (9 result sets) and "Query 9" (new measures), cross-checked in Python for monthly hours and category shares. Screenshots: `screenshots/week5/`.

## Findings
| # | Q | Finding | Key evidence |
|---|---|---|---|
| F1 | Q1 | Viewing peaked in 2022, dipped two years, recovered in 2025 | 42.42bn → 35.38bn (−16.6%) → 33.37bn (−5.7%) → 36.91bn (+10.6%) |
| F2 | Q1 | TV = 70% of hours; non-English gained share from English TV | English TV 47.5% (2022) → 40.4% (2025); non-English TV 23.4% → 30.7%; non-English films 7.1% (2021) → 11.3% (2024) → 9.7% (2025) |
| F3 | Q2 | Animation, Fantasy, Romance stay longest; documentaries leave fastest | Avg weeks: Animation 3.58, Fantasy 3.40, Romance 3.27 vs Documentary 1.87, Reality-TV 2.11 (genres ≥50 titles); Fantasy 117.5m hours/title vs 55.9m avg |
| F4 | Q3 | Non-English gaining in 70 of 93 markets, fastest in South Asia/Africa; falling in Latin America | Asia 33.4→40.4%, Africa 24.6→32.0%, Europe 17.9→22.5%, Oceania 12.6→16.3%, Americas 37.5→33.9%; India +19.3pp, Bangladesh +16.5pp; Guatemala −10.2pp; local-only Japan 50%, Korea 42%; widest title range NZ 1,879, narrowest Pakistan 1,188 |
| F5 | Q4 | Winter peak, spring–summer trough | Avg weekly hours Jan 838m, Dec 808m, Oct 781m vs Aug 627m, Apr 650m (+34% peak vs trough); Nov 699m |
| F6 | Q5 | Higher-rated titles earn more hours and stay longer; no link to reach; weak overall | 8.0+: 165.4m hrs/title, 4.38 wks; <6.0: 32.0m, 2.43 wks; r = 0.24 (ln hours), 0.18 (weeks), 0.03 (countries), n = 2,686 |
| F7 | Q6 | Steam supply doubled, sentiment held; paid > free; F2P/Early Access/Simulation fastest-growing | Releases 12,288 → 24,973 (+103%); positive ratio 83% → 85%; Free 72.8% vs paid 82.6–86.4%; F2P +153%, Early Access +129%, Simulation +127% |

## Recommendations
| # | Decision | Recommendation | KPI to monitor |
|---|---|---|---|
| R1 | D1 Content mix | Prioritise scripted series rated 7.0+ in Drama, Fantasy, Romance, Crime | Hours per title; share of hours from 7.0+ titles |
| R2 | D1 Content mix | Keep non-English TV a core pillar; grow non-English films | Non-English share of hours (≥40%) |
| R3 | D2 Localisation | Expand dubbing/local titles in South Asia and Africa; local originals in Japan/Korea | Non-English and local-only entry share by market |
| R4 | D2 Localisation | Latin America: Spanish/Portuguese dubbing of English-language hits | Entry share of dubbed English titles |
| R5 | D3 Release calendar | Flagships in Oct, Dec, Jan; Apr–Aug for catalogue/mid-tier; avoid November stacking | Avg weekly hours in launch month; weeks in Top 10 |
| R6 | Creator economy (Q6) | Price in paid tiers ($5–29.99); free-to-play as reach play | Positive ratio; owners per game by tier |

## Limitations
Top 10 only (survivorship); 2021 half-year; views only from Jun 2023; Netflix English/Non-English label (Spanish = non-English); IMDb match 82.7% of titles (94.5% of hours); overlapping genres; Russia exit Mar 2022; Steam snapshot (current prices, cumulative reviews, banded owners); association not causation; public aggregated data only (no personal data).

## Measures added (29 total)
- `Avg Weekly Hours = DIVIDE ( [Total Hours Viewed], DISTINCTCOUNT ( Netflix_Global[Week] ) )` (#,0)
- `Non-English Entry Share Change 2022-25 (pp)` = 2025 share − 2022 share with REMOVEFILTERS ( Dim_Date ); blank if either year missing (+0.0%)
