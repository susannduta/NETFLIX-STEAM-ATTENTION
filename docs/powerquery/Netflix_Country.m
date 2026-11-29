let
    Source = Csv.Document(File.Contents(pDataFolder & "Netflix dataset\all-weeks-countries.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Replaced N/A with null" = Table.ReplaceValue(#"Promoted Headers", "N/A", null, Replacer.ReplaceValue, {"season_title"}),
    #"Trimmed Text" = Table.TransformColumns(#"Replaced N/A with null", {{"country_name", Text.Trim, type text}, {"country_iso2", Text.Trim, type text}, {"category", Text.Trim, type text}, {"show_title", Text.Trim, type text}, {"season_title", Text.Trim, type text}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"week", type date}, {"weekly_rank", Int64.Type}, {"cumulative_weeks_in_top_10", Int64.Type}}, "en-US"),
    #"Filtered Study Period" = Table.SelectRows(#"Changed Type", each [week] >= pStudyStart and [week] <= pStudyEnd),
    #"Removed Duplicates" = Table.Distinct(#"Filtered Study Period", {"country_iso2", "week", "category", "weekly_rank"}),
    #"Standardised Format" = Table.AddColumn(#"Removed Duplicates", "Format", each if [category] = "TV" then "TV" else "Film", type text),
    #"Added Rank Points" = Table.AddColumn(#"Standardised Format", "Rank Points", each 11 - [weekly_rank], Int64.Type),
    #"Added Title Key" = Table.AddColumn(#"Added Rank Points", "Title Key", each fnNormalizeTitle([show_title]) & "|" & [Format], type text),
    #"Removed Columns" = Table.RemoveColumns(#"Added Title Key", {"country_name", "category"}),
    #"Renamed Columns" = Table.RenameColumns(#"Removed Columns", {{"country_iso2", "ISO2"}, {"week", "Week"}, {"weekly_rank", "Weekly Rank"}, {"show_title", "Show Title"}, {"season_title", "Season Title"}, {"cumulative_weeks_in_top_10", "Cumulative Weeks in Top 10"}})
in
    #"Renamed Columns"
