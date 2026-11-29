let
    Source = Csv.Document(File.Contents(pDataFolder & "Netflix dataset\netflix_titles.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Removed Unused Columns" = Table.RemoveColumns(#"Promoted Headers", {"director", "cast", "description"}),
    #"Replaced Blanks with null" = Table.ReplaceValue(#"Removed Unused Columns", "", null, Replacer.ReplaceValue, {"country", "date_added", "rating", "duration", "listed_in"}),
    // 3 rows have the duration ("74 min") in the rating column: move it back
    #"Fixed Rating/Duration Shift" = Table.FromRecords(Table.TransformRows(#"Replaced Blanks with null", (r) => if r[rating] <> null and Text.EndsWith(r[rating], " min") then r & [duration = r[rating], rating = null] else r)),
    #"Parsed Date Added" = Table.TransformColumns(#"Fixed Rating/Duration Shift", {{"date_added", each try Date.FromText(Text.Trim(_), [Culture = "en-US"]) otherwise null, type date}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Parsed Date Added", {{"show_id", type text}, {"type", type text}, {"title", type text}, {"country", type text}, {"release_year", Int64.Type}, {"rating", type text}, {"duration", type text}, {"listed_in", type text}}),
    #"Added Format" = Table.AddColumn(#"Changed Type", "Format", each if [type] = "TV Show" then "TV" else "Film", type text),
    #"Added Audience Group" = Table.AddColumn(#"Added Format", "Audience Group", each
        if List.Contains({"TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "G"}, [rating]) then "Kids"
        else if List.Contains({"PG", "TV-PG", "PG-13", "TV-14"}, [rating]) then "Family & Teens"
        else if List.Contains({"R", "TV-MA", "NC-17"}, [rating]) then "Adults"
        else "Not rated", type text),
    #"Added Title Key" = Table.AddColumn(#"Added Audience Group", "Title Key", each fnNormalizeTitle([title]) & "|" & [Format], type text),
    #"Sorted Latest First" = Table.Buffer(Table.Sort(#"Added Title Key", {{"date_added", Order.Descending}})),
    #"Removed Duplicate Keys" = Table.Distinct(#"Sorted Latest First", {"Title Key"})
in
    #"Removed Duplicate Keys"
