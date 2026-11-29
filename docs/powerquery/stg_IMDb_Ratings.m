let
    Source = Csv.Document(File.Contents(pDataFolder & "IMDb\title.ratings.tsv"), [Delimiter="#(tab)", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{"tconst", type text}, {"averageRating", type number}, {"numVotes", Int64.Type}}, "en-US")
in
    #"Changed Type"
