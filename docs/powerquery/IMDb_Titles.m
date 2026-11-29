let
    // Source: IMDb title.basics with only the 10.0M TV-episode rows removed by docs/scripts/extract_imdb_no_episodes.py
    // (performance pre-step T00; every other row is raw, including '\N' codes, shorts, videos and adult titles).
    Source = Csv.Document(File.Contents(pDataFolder & "IMDb\title.basics.no_episodes.tsv"), [Delimiter="#(tab)", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Removed Unused Columns" = Table.SelectColumns(#"Promoted Headers", {"tconst", "titleType", "primaryTitle", "isAdult", "startYear", "runtimeMinutes", "genres"}),
    #"Filtered Film and TV Types" = Table.SelectRows(#"Removed Unused Columns", each List.Contains({"movie", "tvMovie", "tvSpecial", "tvSeries", "tvMiniSeries"}, [titleType])),
    #"Filtered Non-Adult" = Table.SelectRows(#"Filtered Film and TV Types", each [isAdult] = "0"),
    #"Replaced \N with null" = Table.ReplaceValue(#"Filtered Non-Adult", "\N", null, Replacer.ReplaceValue, {"startYear", "runtimeMinutes", "genres"}),
    #"Changed Type" = Table.TransformColumnTypes(#"Replaced \N with null", {{"startYear", Int64.Type}, {"runtimeMinutes", Int64.Type}}, "en-US"),
    #"Added Format" = Table.AddColumn(#"Changed Type", "Format", each if List.Contains({"tvSeries", "tvMiniSeries"}, [titleType]) then "TV" else "Film", type text),
    #"Added Title Key" = Table.AddColumn(#"Added Format", "Title Key", each fnNormalizeTitle([primaryTitle]) & "|" & [Format], type text),
    // Only titles whose normalised name appears in a Netflix Top 10 can ever match: keep those before the large ratings merge.
    NetflixKeys = Table.Buffer(Table.Distinct(Table.Combine({Table.SelectColumns(Netflix_Global, {"Title Key"}), Table.SelectColumns(Netflix_Country, {"Title Key"})}))),
    #"Kept Titles Seen on Netflix" = Table.RemoveColumns(Table.NestedJoin(#"Added Title Key", {"Title Key"}, NetflixKeys, {"Title Key"}, "NK", JoinKind.Inner), {"NK"}),
    #"Merged Ratings (rated only)" = Table.NestedJoin(#"Kept Titles Seen on Netflix", {"tconst"}, stg_IMDb_Ratings, {"tconst"}, "Ratings", JoinKind.Inner),
    #"Expanded Ratings" = Table.ExpandTableColumn(#"Merged Ratings (rated only)", "Ratings", {"averageRating", "numVotes"}),
    // Several IMDb titles can share a name (remakes, same-name films). Keep the most-voted one per Title Key.
    #"Kept Most-Voted per Key" = Table.Group(#"Expanded Ratings", {"Title Key"}, {{"Best", each Table.Max(_, "numVotes"), type record}}),
    #"Expanded Best Match" = Table.ExpandRecordColumn(#"Kept Most-Voted per Key", "Best", {"tconst", "titleType", "primaryTitle", "startYear", "runtimeMinutes", "genres", "averageRating", "numVotes"})
in
    #"Expanded Best Match"
