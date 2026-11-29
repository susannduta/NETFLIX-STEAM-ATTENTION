# Power Query transformation log

Project: DSA 3050A Streaming & Creator Economy | File: `streamlined.pbix` | Updated 29 Nov 2026

Step names match the Applied Steps in Power BI. Row counts verified by `docs/stepcounts.py` (Python) and by the DAX QA query in the model.

| ID | Query | Applied step | Operation | Justification | Evidence |
|---|---|---|---|---|---|
| T00 | IMDb title.basics (pre-step) | docs/scripts/extract_imdb_no_episodes.py | Pre-extraction for performance: drop tvEpisode rows only | 10.0M episode rows can never appear in a Netflix Top 10, and loading the full 1.1 GB file exhausted Power Query memory on the project PC. All other rows are kept raw, so the cleaning remains in Power Query. | 12,979,994 -> 2,930,933 (10,049,061 episodes removed); output checked by MD5 |
| T01 | pDataFolder, pStudyStart, pStudyEnd | (parameters) | Parameterise source path and study window | One place to change the data folder or study period; makes the file reproducible on another computer (README instructions). | 3 parameters (not loaded); used by all source queries |
| T02 | fnNormalizeTitle | (custom function) | Custom function: normalise titles | Netflix and IMDb spell the same title differently (case, curly quotes, dashes, '&', double spaces). A single reusable function keeps matching rules consistent. | Used in 4 queries |
| T03 | Netflix_Global | Source | Re-import with QuoteStyle.Csv and parameterised path | Original import used QuoteStyle.None and a hard-coded path; CSV quoting protects titles containing commas. | 11,240 rows |
| T04 | Netflix_Global | Replaced N/A with null | Replace values (text 'N/A' -> null) | Films carry the literal text 'N/A' in season_title; treated as a real value it would appear as a 'season' in visuals and counts. | 5,793 cells |
| T05 | Netflix_Global | Trimmed Text | Trim text columns | Removes stray spaces that would split one category/title into two. | 3 columns |
| T06 | Netflix_Global | Changed Type | Set data types with en-US locale | Explicit locale avoids decimal/date mis-parsing on machines with other regional settings (runtime '1.6833'). | 6 columns typed |
| T07 | Netflix_Global | Filtered Study Period | Filter rows: week between pStudyStart and pStudyEnd | Analysis window is Jul 2021 - Dec 2025; later weeks (to Nov 2026) are out of scope. | 11,240 -> 9,400 |
| T08 | Netflix_Global | Removed Duplicates | Remove duplicates on grain (week, category, rank) | Enforces the fact-table grain: exactly one title per rank per category per week. | 9,400 -> 9,400 (0 duplicates) |
| T09 | Netflix_Global | Added Format / Added Language | Conditional columns split from 'category' | 'Films (Non-English)' mixes two attributes; separating Format and Language lets each be sliced independently (Q1, Q3). | 2 new columns |
| T10 | Netflix_Global | Added Metric Era | Conditional column flagging methodology change | Netflix published views only from 18 Jun 2023 and switched ranking metric; the flag stops invalid before/after comparisons. | 1 new column |
| T11 | Netflix_Global | Added Title Key | Custom column: normalised title + format | Surrogate key linking facts to Dim_Title and to IMDb; format is included because a film and a series can share a name. | 3,010 distinct titles |
| T12 | Netflix_Global | Renamed Columns | Rename to business-friendly names | Readable field names in the report (e.g., 'Hours Viewed'). | 9 columns |
| T13 | Netflix_Country | Replaced N/A with null | Replace values | Same 'N/A' issue as T04. | 267,701 cells |
| T14 | Netflix_Country | Filtered Study Period | Filter rows | Study window. | 523,360 -> 437,800 |
| T15 | Netflix_Country | Removed Duplicates | Remove duplicates on grain (country, week, category, rank) | Grain integrity check. | 437,800 -> 437,800 (0 duplicates) |
| T16 | Netflix_Country | Standardised Format | Standardise category values | 'Films' here vs 'Films (English)' in the global file; both standardised to Film/TV so one Format slicer works across tables. | 1 new column |
| T17 | Netflix_Country | Added Rank Points | Custom column 11 - rank | Country files have no viewing hours; rank points (rank 1 = 10 points) give a volume-free popularity measure for countries (Q3). | 1 new column |
| T18 | Netflix_Country | Removed Columns | Remove country_name and category | Country name moves to Dim_Country (normalisation); category replaced by Format. Saves ~438k text values. | 8 -> 9 columns after additions |
| T19 | Dim_Country | Removed Duplicates | Distinct countries from raw file | Builds the country dimension (one row per ISO2). | 523,360 -> 94 |
| T20 | Dim_Country | Merged UN Regions | Merge with UN M49 reference table | Adds Region and Sub-region for geographic comparison, using the UN grouping Netflix itself uses. | 94 of 94 matched (0 'Unassigned') |
| T21 | Dim_Country | Added Market Note | Conditional column | Russia has data only to Feb 2022 (Netflix exit); flagged so its low counts are not misread. | 1 country flagged |
| T22 | Netflix_Catalogue | Removed Unused Columns | Remove director, cast, description | Long free text not needed for the questions; reduces size and privacy surface. | 12 -> 9 columns |
| T23 | Netflix_Catalogue | Fixed Rating/Duration Shift | Row-level correction | 3 rows hold a duration ('74 min') in the rating column; moved back to duration. | 3 rows |
| T24 | Netflix_Catalogue | Parsed Date Added | Parse 'September 25, 2021' text to date | Text dates with leading spaces failed default typing. | 8,797 parsed; 10 blank -> null |
| T25 | Netflix_Catalogue | Added Audience Group | Map maturity rating to audience group | Turns 14 rating codes into 4 audience segments (Kids, Family & Teens, Adults, Not rated) for the 'audience groups' question. | 1 new column |
| T26 | Netflix_Catalogue | Removed Duplicate Keys | Sort latest first + remove duplicate Title Keys | Keeps one catalogue entry per title so the merge into Dim_Title cannot duplicate rows. | 8,807 -> 8,801 |
| T27 | IMDb_Titles | Removed Unused Columns | Keep 7 of 9 columns | originalTitle/endYear not used. | 9 -> 7 columns |
| T28 | IMDb_Titles | Filtered Film and TV Types | Filter rows by titleType | Removes shorts (1.17M), videos and video games that can never appear in a Netflix Top 10 (TV episodes already removed in T00). | 2,930,933 -> 1,364,501 |
| T29 | IMDb_Titles | Filtered Non-Adult | Filter rows isAdult = 0 | Adult titles are outside Netflix's catalogue and the project's scope. | 1,364,501 -> 1,351,615 |
| T30 | IMDb_Titles | Replaced \N with null | Replace IMDb missing-value code | IMDb writes missing values as the text '\N', which Power BI profiles as 0% empty (screenshot W1-06). | startYear, runtimeMinutes, genres |
| T31 | IMDb_Titles | NetflixKeys / Kept Titles Seen on Netflix | Semi-join (inner merge) on Title Key with distinct Netflix keys | Only IMDb titles whose name appears in a Netflix Top 10 can match. Filtering before the 1.7M-row ratings merge cut memory use enough for the load to complete. | 2,930,933-row extract -> titles whose name appears on Netflix |
| T32 | IMDb_Titles | Merged Ratings (rated only) | Inner join with stg_IMDb_Ratings | Adds rating and votes; unrated titles have no votes and effectively never chart. | matched candidates -> rated only |
| T33 | IMDb_Titles | Kept Most-Voted per Key | Group by Title Key, keep max numVotes | Same-name titles (remakes) would duplicate matches; the most-voted is the most likely Netflix title. | one row per matched Title Key (8,850) |
| T34 | title akas | (query deleted) | Exclude dataset | 60.5M rows of alternate titles; not required at the achieved match rate. Kept in the file, not loaded. | 60,512,284 rows; removed from the file |
| T35 | Dim_Title | Removed Duplicate Keys | Append global + country titles, distinct | Single title dimension shared by both Netflix fact tables. | 10,705 titles |
| T36 | Dim_Title | Labelled Local-Only Titles | Replace null language | Titles that charted only in country lists have no global language category; labelled instead of left blank. | Language filled for all |
| T37 | Dim_Title | Merged IMDb | Left join on Title Key | Enriches each Netflix title with genre, release year and rating. | 8,850 of 10,705 matched (82.7%); 94.5% of hours |
| T38 | Dim_Title | Added Match Status / Rating Band | Conditional columns | Makes the match rate visible in the report and groups ratings into bands for comparison (Q5). | 2 new columns |
| T39 | Dim_Title | Merged Catalogue | Left join to Netflix_Catalogue | Adds maturity rating and audience group where the 2021 catalogue covers the title. | 'Not in catalogue' where absent |
| T40 | Steam_Games | Removed Faulty Header Row / Applied Corrected Headers | Rebuild header (40 names) | Header row lists 39 names for 40 fields ('DiscountDLC count'); all columns after Price were shifted (screenshot W1-02). | 125,856 -> 125,855 (header row removed) |
| T41 | Steam_Games | Removed Unused Columns | Remove 15 columns | Long text, URLs, images and two-week playtime are irrelevant to the questions; they dominated file size. | 40 -> 25 columns |
| T42 | Steam_Games | Replaced Blanks with null | Replace empty strings | Empty developer/genre strings should count as missing, not as a category called ''. | 5 columns |
| T43 | Steam_Games | Changed Type / Removed Rows with Type Errors | Type 24 columns (en-US), drop error rows | Correct numeric/date/logical types; any row that fails conversion is removed rather than breaking refresh. | 125,855 -> 125,855 (0 errors) |
| T44 | Steam_Games | Filtered Valid Released Games | Filter rows | Removes games with no name or released after the study end (unreleased/upcoming titles have no engagement data). | 125,855 -> 122,538 |
| T45 | Steam_Games | Removed Duplicate AppIDs | Remove duplicates on AppID | Grain: one row per game. | 122,538 -> 122,538 (0 duplicates) |
| T46 | Steam_Games | Added Owners Midpoint / Price Tier / Total Reviews / Language Count / In Study Period | Derived columns | Owner bands ('20000 - 50000') become a numeric midpoint; price tiers and review totals support Q6; language count measures localisation. | 5 new columns |
