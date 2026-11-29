let
    Source = Csv.Document(File.Contents(pDataFolder & "Netflix dataset\all-weeks-global.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Replaced N/A with null" = Table.ReplaceValue(#"Promoted Headers", "N/A", null, Replacer.ReplaceValue, {"season_title", "runtime", "weekly_views"}),
    #"Trimmed Text" = Table.TransformColumns(#"Replaced N/A with null", {{"category", Text.Trim, type text}, {"show_title", Text.Trim, type text}, {"season_title", Text.Trim, type text}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"week", type date}, {"weekly_rank", Int64.Type}, {"weekly_hours_viewed", Int64.Type}, {"runtime", type number}, {"weekly_views", Int64.Type}, {"cumulative_weeks_in_top_10", Int64.Type}}, "en-US"),
    #"Filtered Study Period" = Table.SelectRows(#"Changed Type", each [week] >= pStudyStart and [week] <= pStudyEnd),
    #"Removed Duplicates" = Table.Distinct(#"Filtered Study Period", {"week", "category", "weekly_rank"}),
    #"Added Format" = Table.AddColumn(#"Removed Duplicates", "Format", each if Text.StartsWith([category], "TV") then "TV" else "Film", type text),
    #"Added Language" = Table.AddColumn(#"Added Format", "Language", each if Text.Contains([category], "Non-English") then "Non-English" else "English", type text),
    #"Added Metric Era" = Table.AddColumn(#"Added Language", "Metric Era", each if [week] >= #date(2023, 6, 18) then "Views published (from 18 Jun 2023)" else "Hours only (before 18 Jun 2023)", type text),
    #"Added Title Key" = Table.AddColumn(#"Added Metric Era", "Title Key", each fnNormalizeTitle([show_title]) & "|" & [Format], type text),
    #"Renamed Columns" = Table.RenameColumns(#"Added Title Key", {{"week", "Week"}, {"category", "Category"}, {"weekly_rank", "Weekly Rank"}, {"show_title", "Show Title"}, {"season_title", "Season Title"}, {"weekly_hours_viewed", "Hours Viewed"}, {"runtime", "Runtime (hrs)"}, {"weekly_views", "Views"}, {"cumulative_weeks_in_top_10", "Cumulative Weeks in Top 10"}})
in
    #"Renamed Columns"
