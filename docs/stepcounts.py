import pandas as pd, re, json, os, csv
D=os.path.expanduser("~/mnt/DSA3050 PROJECT/Streaming"); R={}
S,E=pd.Timestamp("2021-07-01"),pd.Timestamp("2025-12-31")
def norm(s):
    s=str(s).strip().lower().replace("’","'").replace("‘","'").replace("–","-").replace("—","-").replace("&","and")
    return re.sub(r" +"," ",s)
# Netflix global
g=pd.read_csv(f"{D}/Netflix dataset/all-weeks-global.csv",encoding="utf-8-sig",dtype=str,keep_default_na=False)
r=[("Source / Promoted Headers",len(g))]
na=int((g[["season_title","runtime","weekly_views"]]=="N/A").sum().sum()); r.append((f"Replaced N/A with null ({na} cells)",len(g)))
g=g.replace({"season_title":{"N/A":None},"runtime":{"N/A":None},"weekly_views":{"N/A":None}})
g["week"]=pd.to_datetime(g.week); r.append(("Changed Type",len(g)))
g=g[(g.week>=S)&(g.week<=E)]; r.append(("Filtered Study Period",len(g)))
d=g.duplicated(["week","category","weekly_rank"]).sum(); g=g.drop_duplicates(["week","category","weekly_rank"]); r.append((f"Removed Duplicates ({d} removed)",len(g)))
g["Format"]=g.category.str.startswith("TV").map({True:"TV",False:"Film"}); g["Language"]=g.category.str.contains("Non-English").map({True:"Non-English",False:"English"})
g["key"]=g.show_title.map(norm)+"|"+g.Format
R["Netflix_Global"]=dict(steps=r,final=len(g),weeks=int(g.week.nunique()),hours=int(g.weekly_hours_viewed.astype(int).sum()),views_rows=int(g.weekly_views.notna().sum()),titles=int(g.key.nunique()))
# Netflix country
c=pd.read_csv(f"{D}/Netflix dataset/all-weeks-countries.csv",encoding="utf-8-sig",dtype=str,keep_default_na=False)
r=[("Source / Promoted Headers",len(c))]
na=int((c.season_title=="N/A").sum()); r.append((f"Replaced N/A with null ({na} cells)",len(c)))
c["week"]=pd.to_datetime(c.week); c=c[(c.week>=S)&(c.week<=E)]; r.append(("Filtered Study Period",len(c)))
d=c.duplicated(["country_iso2","week","category","weekly_rank"]).sum(); c=c.drop_duplicates(["country_iso2","week","category","weekly_rank"]); r.append((f"Removed Duplicates ({d} removed)",len(c)))
c["Format"]=c.category.map({"TV":"TV","Films":"Film"}); c["key"]=c.show_title.map(norm)+"|"+c.Format
R["Netflix_Country"]=dict(steps=r,final=len(c),countries=int(c.country_iso2.nunique()),titles=int(c.key.nunique()))
R["Dim_Title_rows"]=int(pd.concat([g.key,c.key]).nunique())
# catalogue
t=pd.read_csv(f"{D}/Netflix dataset/netflix_titles.csv",dtype=str,keep_default_na=False)
r=[("Source / Promoted Headers",len(t))]
sh=int(t.rating.str.endswith(" min").sum()); r.append((f"Fixed Rating/Duration Shift ({sh} rows)",len(t)))
t["Format"]=t.type.map({"TV Show":"TV","Movie":"Film"}); t["key"]=t.title.map(norm)+"|"+t.Format
d=t.key.duplicated().sum(); r.append((f"Removed Duplicate Keys ({d} removed)",len(t)-d))
R["Netflix_Catalogue"]=dict(steps=r,final=int(len(t)-d))
# Steam
f=f"{D}/Games dataset/games.csv"
with open(f,encoding="utf-8") as fh: hdr=next(csv.reader(fh))
names=[]; [names.extend(["Discount","DLC count"]) if h=="DiscountDLC count" else names.append(h) for h in hdr]
st=pd.read_csv(f,header=None,skiprows=1,names=names,dtype=str,keep_default_na=False,usecols=["AppID","Name","Release date","Price","Positive","Negative","Genres","Estimated owners"])
r=[("Source (40 columns)",len(st)+1),("Removed Faulty Header Row",len(st)),("Applied Corrected Headers",len(st))]
st["rd"]=pd.to_datetime(st["Release date"],errors="coerce",format="mixed")
bad=st.rd.isna()|pd.to_numeric(st.Price,errors="coerce").isna()
r.append((f"Removed Rows with Type Errors ({int(bad.sum())})",int((~bad).sum())))
st=st[~bad]; keep=(st.Name!="")&(st.rd<=E)
r.append((f"Filtered Valid Released Games ({int((~keep).sum())} removed: blank name or released after 31 Dec 2025)",int(keep.sum())))
st=st[keep]; d=st.AppID.duplicated().sum(); st=st.drop_duplicates("AppID"); r.append((f"Removed Duplicate AppIDs ({d})",len(st)))
R["Steam_Games"]=dict(steps=r,final=len(st),in_period=int((st.rd>=S).sum()),free=int((pd.to_numeric(st.Price)==0).sum()))
gen=st[st.Genres!=""].Genres.str.split(",").explode().str.strip()
R["Steam_Genre"]=dict(final=int(len(gen)),distinct=int(gen.nunique()),games_without_genre=int((st.Genres=="").sum()))
json.dump(R,open(os.path.expanduser("~/work/stepcounts.json"),"w"),indent=1,default=int)
print(json.dumps(R,indent=1,default=int))
