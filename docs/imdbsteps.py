import pandas as pd, re, os, json
D=os.path.expanduser("~/mnt/DSA3050 PROJECT/Streaming")
def norm(s):
    s=str(s).strip().lower().replace("’","'").replace("‘","'").replace("–","-").replace("—","-").replace("&","and")
    return re.sub(r" +"," ",s)
types={"movie":"Film","tvMovie":"Film","tvSpecial":"Film","tvSeries":"TV","tvMiniSeries":"TV"}
r=pd.read_csv(f"{D}/IMDb/title.ratings.tsv",sep="\t").set_index("tconst")
n_t=n_a=0; parts=[]
for ch in pd.read_csv(f"{D}/IMDb/title.basics.tsv",sep="\t",dtype=str,quoting=3,keep_default_na=False,chunksize=1_000_000,usecols=["tconst","titleType","primaryTitle","isAdult","genres"]):
    ch=ch[ch.titleType.isin(types)]; n_t+=len(ch); ch=ch[ch.isAdult=="0"]; n_a+=len(ch); parts.append(ch)
b=pd.concat(parts); nN=int((b.genres=="\\N").sum())
b=b[b.tconst.isin(r.index)].join(r,on="tconst"); n_r=len(b)
b["key"]=b.primaryTitle.map(norm)+"|"+b.titleType.map(types)
best=b.sort_values("numVotes",ascending=False).drop_duplicates("key")
m=json.load(open("stepcounts.json"))
import itertools
out=dict(types=n_t,nonadult=n_a,genres_N_in_kept=nN,rated=n_r,best_per_key=len(best))
# match on Dim_Title keys
g=pd.read_csv(f"{D}/Netflix dataset/all-weeks-global.csv",encoding="utf-8-sig",dtype=str,keep_default_na=False)
c=pd.read_csv(f"{D}/Netflix dataset/all-weeks-countries.csv",encoding="utf-8-sig",dtype=str,keep_default_na=False)
for d in (g,c): d["week"]=pd.to_datetime(d.week)
g=g[(g.week>="2021-07-01")&(g.week<="2025-12-31")]; c=c[(c.week>="2021-07-01")&(c.week<="2025-12-31")]
g["key"]=g.show_title.map(norm)+"|"+g.category.str.startswith("TV").map({True:"TV",False:"Film"})
c["key"]=c.show_title.map(norm)+"|"+c.category.map({"TV":"TV","Films":"Film"})
keys=pd.Series(pd.concat([g.key,c.key]).unique()); matched=keys.isin(set(best.key))
out.update(dim_title=len(keys),matched=int(matched.sum()),match_pct=round(matched.mean()*100,1))
gm=g.key.isin(set(best.key)); out["hours_weighted_pct"]=round(g[gm].weekly_hours_viewed.astype(int).sum()/g.weekly_hours_viewed.astype(int).sum()*100,1)
gl=g.drop_duplicates("key"); out["global_titles"]=len(gl); out["global_matched_pct"]=round(gl.key.isin(set(best.key)).mean()*100,1)
mt=best[best.key.isin(set(keys))]; out["title_genre_rows"]=int(mt.genres.replace("\\N","Unknown").str.split(",").explode().shape[0] + (~matched).sum())
m["IMDb"]=out; json.dump(m,open("stepcounts.json","w"),indent=1,default=int); print(out)
