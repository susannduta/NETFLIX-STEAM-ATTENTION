let
    Source = Table.SelectColumns(Dim_Title, {"Title Key", "Genres"}),
    #"Split Genres into Rows" = Table.ExpandListColumn(Table.TransformColumns(Source, {{"Genres", each Text.Split(_, ","), type list}}), "Genres"),
    #"Trimmed Genre" = Table.TransformColumns(#"Split Genres into Rows", {{"Genres", Text.Trim, type text}}),
    #"Renamed Columns" = Table.RenameColumns(#"Trimmed Genre", {{"Genres", "Genre"}}),
    #"Removed Duplicates" = Table.Distinct(#"Renamed Columns")
in
    #"Removed Duplicates"
