let
    Titles = Table.Combine({
        Table.SelectColumns(Netflix_Global, {"Title Key", "Show Title", "Format"}),
        Table.SelectColumns(Netflix_Country, {"Title Key", "Show Title", "Format"})}),
    #"Removed Duplicate Keys" = Table.Distinct(Titles, {"Title Key"}),
    GlobalLanguage = Table.Distinct(Table.SelectColumns(Netflix_Global, {"Title Key", "Language"}), {"Title Key"}),
    #"Merged Global Language" = Table.NestedJoin(#"Removed Duplicate Keys", {"Title Key"}, GlobalLanguage, {"Title Key"}, "G", JoinKind.LeftOuter),
    #"Expanded Language" = Table.ExpandTableColumn(#"Merged Global Language", "G", {"Language"}),
    #"Labelled Local-Only Titles" = Table.ReplaceValue(#"Expanded Language", null, "Local charts only", Replacer.ReplaceValue, {"Language"}),
    #"Merged IMDb" = Table.NestedJoin(#"Labelled Local-Only Titles", {"Title Key"}, IMDb_Titles, {"Title Key"}, "IMDb", JoinKind.LeftOuter),
    #"Expanded IMDb" = Table.ExpandTableColumn(#"Merged IMDb", "IMDb", {"tconst", "startYear", "runtimeMinutes", "genres", "averageRating", "numVotes"}, {"IMDb ID", "Release Year", "Runtime (min)", "Genres", "IMDb Rating", "IMDb Votes"}),
    #"Added Match Status" = Table.AddColumn(#"Expanded IMDb", "IMDb Match", each if [IMDb ID] = null then "Unmatched" else "Matched", type text),
    #"Replaced Missing Genres" = Table.ReplaceValue(#"Added Match Status", null, "Unknown", Replacer.ReplaceValue, {"Genres"}),
    #"Added Rating Band" = Table.AddColumn(#"Replaced Missing Genres", "Rating Band", each
        if [IMDb Rating] = null then "No rating"
        else if [IMDb Rating] < 6 then "Below 6.0"
        else if [IMDb Rating] < 7 then "6.0 - 6.9"
        else if [IMDb Rating] < 8 then "7.0 - 7.9"
        else "8.0 and above", type text),
    #"Merged Catalogue" = Table.NestedJoin(#"Added Rating Band", {"Title Key"}, Netflix_Catalogue, {"Title Key"}, "Cat", JoinKind.LeftOuter),
    #"Expanded Catalogue" = Table.ExpandTableColumn(#"Merged Catalogue", "Cat", {"rating", "Audience Group"}, {"Maturity Rating", "Audience Group"}),
    #"Replaced Missing Audience" = Table.ReplaceValue(#"Expanded Catalogue", null, "Not in catalogue", Replacer.ReplaceValue, {"Audience Group"}),
    #"Changed Type" = Table.TransformColumnTypes(#"Replaced Missing Audience", {{"Release Year", Int64.Type}, {"Runtime (min)", Int64.Type}, {"IMDb Rating", type number}, {"IMDb Votes", Int64.Type}})
in
    #"Changed Type"
