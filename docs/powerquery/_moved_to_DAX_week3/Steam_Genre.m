let
    Source = Table.SelectColumns(Steam_Games, {"AppID", "Genres"}),
    #"Filtered Games with Genres" = Table.SelectRows(Source, each [Genres] <> null),
    #"Split Genres into Rows" = Table.ExpandListColumn(Table.TransformColumns(#"Filtered Games with Genres", {{"Genres", each Text.Split(_, ","), type list}}), "Genres"),
    #"Trimmed Genre" = Table.TransformColumns(#"Split Genres into Rows", {{"Genres", Text.Trim, type text}}),
    #"Renamed Columns" = Table.RenameColumns(#"Trimmed Genre", {{"Genres", "Genre"}}),
    #"Removed Duplicates" = Table.Distinct(#"Renamed Columns")
in
    #"Removed Duplicates"
