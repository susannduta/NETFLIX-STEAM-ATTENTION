let
    Source = Csv.Document(File.Contents(pDataFolder & "Games dataset\games.csv"), [Delimiter=",", Columns=40, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    // The file's header row has 39 names for 40 columns ("DiscountDLC count" should be two). Drop it and apply the correct 40 names.
    #"Removed Faulty Header Row" = Table.Skip(Source, 1),
    CorrectHeaders = {"AppID", "Name", "Release date", "Estimated owners", "Peak CCU", "Required age", "Price", "Discount", "DLC count", "About the game", "Supported languages", "Full audio languages", "Reviews", "Header image", "Website", "Support url", "Support email", "Windows", "Mac", "Linux", "Metacritic score", "Metacritic url", "User score", "Positive", "Negative", "Score rank", "Achievements", "Recommendations", "Notes", "Average playtime forever", "Average playtime two weeks", "Median playtime forever", "Median playtime two weeks", "Developers", "Publishers", "Categories", "Genres", "Tags", "Screenshots", "Movies"},
    #"Applied Corrected Headers" = Table.RenameColumns(#"Removed Faulty Header Row", List.Zip({Table.ColumnNames(#"Removed Faulty Header Row"), CorrectHeaders})),
    #"Removed Unused Columns" = Table.RemoveColumns(#"Applied Corrected Headers", {"About the game", "Full audio languages", "Reviews", "Header image", "Website", "Support url", "Support email", "Metacritic url", "Score rank", "Notes", "Average playtime two weeks", "Median playtime two weeks", "Tags", "Screenshots", "Movies"}),
    #"Replaced Blanks with null" = Table.ReplaceValue(#"Removed Unused Columns", "", null, Replacer.ReplaceValue, {"Name", "Developers", "Publishers", "Categories", "Genres"}),
    #"Changed Type" = Table.TransformColumnTypes(#"Replaced Blanks with null", {{"AppID", Int64.Type}, {"Name", type text}, {"Release date", type date}, {"Estimated owners", type text}, {"Peak CCU", Int64.Type}, {"Required age", Int64.Type}, {"Price", type number}, {"Discount", Int64.Type}, {"DLC count", Int64.Type}, {"Windows", type logical}, {"Mac", type logical}, {"Linux", type logical}, {"Metacritic score", Int64.Type}, {"User score", Int64.Type}, {"Positive", Int64.Type}, {"Negative", Int64.Type}, {"Achievements", Int64.Type}, {"Recommendations", Int64.Type}, {"Average playtime forever", Int64.Type}, {"Median playtime forever", Int64.Type}, {"Developers", type text}, {"Publishers", type text}, {"Categories", type text}, {"Genres", type text}}, "en-US"),
    #"Removed Rows with Type Errors" = Table.RemoveRowsWithErrors(#"Changed Type", {"AppID", "Release date", "Price", "Positive", "Negative"}),
    #"Filtered Valid Released Games" = Table.SelectRows(#"Removed Rows with Type Errors", each [Name] <> null and [Release date] <> null and [Release date] <= pStudyEnd),
    #"Removed Duplicate AppIDs" = Table.Distinct(#"Filtered Valid Released Games", {"AppID"}),
    #"Added Owners Midpoint" = Table.AddColumn(#"Removed Duplicate AppIDs", "Owners (midpoint)", each let p = Text.Split([Estimated owners], " - ") in (Number.From(p{0}) + Number.From(p{1})) / 2, type number),
    #"Added Price Tier" = Table.AddColumn(#"Added Owners Midpoint", "Price Tier", each
        if [Price] = 0 then "Free"
        else if [Price] < 5 then "Under $5"
        else if [Price] < 15 then "$5 - $14.99"
        else if [Price] < 30 then "$15 - $29.99"
        else "$30 and above", type text),
    #"Added Total Reviews" = Table.AddColumn(#"Added Price Tier", "Total Reviews", each [Positive] + [Negative], Int64.Type),
    #"Added Language Count" = Table.AddColumn(#"Added Total Reviews", "Supported Language Count", each if [Supported languages] = null or [Supported languages] = "[]" then 0 else List.Count(Text.Split([Supported languages], ",")), Int64.Type),
    #"Added In Study Period" = Table.AddColumn(#"Added Language Count", "In Study Period", each [Release date] >= pStudyStart, type logical),
    #"Removed Raw Language List" = Table.RemoveColumns(#"Added In Study Period", {"Supported languages"})
in
    #"Removed Raw Language List"
