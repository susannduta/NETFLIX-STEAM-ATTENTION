# Defence notes: likely questions and answers

Presentation: 10–12 minutes (slide timings are in the speaker notes), then a 2-minute live demo, then questions.

## Data and preparation
**Why Netflix Top 10 and not full viewing data?** It is the only public, official, weekly source with hours viewed. We state survivorship as a limitation: only hits are visible.

**How did you join Netflix to IMDb without IDs?** A custom function normalises titles (case, quotes, dashes, "&", spaces). The key is title + format, and we keep the most-voted IMDb match per key. 82.7% of titles matched, covering 94.5% of hours; unmatched titles keep the genre "Unknown".

**Why pre-extract IMDb in Python?** title.basics is 1.1 GB, and 10M of its rows are TV episodes, which can never appear in a Top 10. Removing only those rows (step T00, logged) let refresh finish on a 2 GB-RAM PC. No other filtering is done outside Power Query.

**Hardest cleaning issue?** Steam's header row lists 39 names for 40 fields, so every column after Price was shifted. We rebuilt the header, and there are 0 conversion errors.

**How do you know the numbers are right?** Every count, total and measure was recomputed in Python from the raw files and matched exactly (e.g. 168,363,920,000 hours). The QA and validation queries are saved inside the .pbix.

## Model and DAX
**Why a star schema?** Facts hold events at a fixed grain and dimensions filter them in one direction. That is simpler and faster, and it avoids ambiguous filter paths. One date table serves Netflix weeks and Steam release dates.

**Why bidirectional filters on the bridges?** A title can have up to three genres, so a Genre slicer has to filter titles, which then filter facts. Bidirectional filtering is limited to those two relationships.

**Explain a time-intelligence measure.** Hours Viewed YoY % = (hours − hours in the same period last year) ÷ last year, using SAMEPERIODLASTYEAR on the marked date table. The card uses a latest-year version, because comparing all years against shifted dates would give a misleading +28%.

**Why average weekly hours for seasonality?** Months have four or five Netflix weeks, and 2021 covers only July–December, so raw monthly totals are biased. The weekly average removes both effects.

## Findings and recommendations
**Does a high IMDb rating cause more viewing?** We only show association. 8.0+ titles average 165m hours against 32m below 6.0, but r = 0.24 overall and 0.03 with reach.

**Why is non-English falling in Latin America?** Netflix labels Spanish-language titles as non-English, so the fall means English-language titles gained share there. That is why R4 recommends dubbing English hits.

**How feasible are the recommendations?** They use existing budgets and decisions (acquisition scorecards, the dubbing budget, the release calendar) and can be tracked in this dashboard. R3 and R5 should be piloted first.

## Live demo script (2 min)
1. Executive Pulse: set Year = 2024 (33.4bn hours; YoY −5.7%). Clear it.
2. Right-click Bridgerton in the table → Drill through → Title Details → Back.
3. Segment & Geography: click Asia to cross-filter; hover over a genre bar for the tooltip page.
4. Decisions & Action: walk through D1 (rating bands), D2 (share change) and D3 (months), then the recommendations.
