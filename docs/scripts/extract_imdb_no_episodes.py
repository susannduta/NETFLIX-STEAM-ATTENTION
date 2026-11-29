"""Pre-extraction for performance (documented in the transformation log as T00).
Removes only rows with titleType == 'tvEpisode' (10.0M of 13.0M rows) from IMDb title.basics.tsv.
Episodes can never appear in a Netflix Top 10 (Netflix ranks shows/seasons and films).
Every other row is written unchanged (raw '\\N' codes, shorts, videos, adult titles kept),
so all real cleaning still happens in Power Query.
Usage: python extract_imdb_no_episodes.py "<path to IMDb folder>"
"""
import sys, os
folder = sys.argv[1]
src = os.path.join(folder, "title.basics.tsv")
dst = os.path.join(folder, "title.basics.no_episodes.tsv")
n_in = n_out = 0
with open(src, encoding="utf-8", newline="") as fi, open(dst, "w", encoding="utf-8", newline="") as fo:
    header = fi.readline(); fo.write(header)
    for line in fi:
        n_in += 1
        if line.split("\t", 2)[1] != "tvEpisode":
            fo.write(line); n_out += 1
print(f"rows read: {n_in:,}  rows written: {n_out:,}  episodes removed: {n_in - n_out:,}")
