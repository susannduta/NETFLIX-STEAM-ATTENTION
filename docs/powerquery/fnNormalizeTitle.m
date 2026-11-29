// Normalises a title so Netflix and IMDb names can be matched:
// lower-case, trim, curly quotes/dashes to plain, "&" to "and", collapse spaces.
(t as nullable text) as nullable text =>
    if t = null then null else
    let
        Lower      = Text.Lower(Text.Trim(Text.Clean(t))),
        Quotes     = Text.Replace(Text.Replace(Lower, "’", "'"), "‘", "'"),
        Dashes     = Text.Replace(Text.Replace(Quotes, "–", "-"), "—", "-"),
        Ampersand  = Text.Replace(Dashes, "&", "and"),
        OneSpace   = Text.Combine(List.Select(Text.Split(Ampersand, " "), each _ <> ""), " ")
    in
        OneSpace
