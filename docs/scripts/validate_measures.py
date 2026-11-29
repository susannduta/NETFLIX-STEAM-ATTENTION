"""Independent Python calculation of the DAX measures (study period Jul 2021 - Dec 2025) for validation."""
import pandas as pd, numpy as np, csv, re, json, os, sys
D = sys.argv[1]
def norm(s):
    s=str(s).strip().lower().replace("’","'").replace("‘","'").replace("–","-").replace("—","-").replace("&","and"); return re.sub(r" +"," ",s)
g=pd.read_csv(f"{D}/Netflix dataset/all-weeks-global.csv",encoding="utf-8-sig",keep_default_na=False,na_values={"weekly_views":["","N/A"],"runtime":["","N/A"]})
g["week"]=pd.to_datetime(g.week); g=g[(g.week>="2021-07-01")&(g.week<="2025-12-31")].copy()
g["Format"]=np.where(g.category.str.startswith("TV"),"TV","Film"); g["Language"]=np.where(g.category.str.contains("Non-English"),"Non-English","English")
g["key"]=g.show_title.map(norm)+"|"+g.Format
c=pd.read_csv(f"{D}/Netflix dataset/all-weeks-countries.csv",encoding="utf-8-sig",keep_default_na=False)
c["week"]=pd.to_datetime(c.week); c=c[(c.week>="2021-07-01")&(c.week<="2025-12-31")].copy()
c["Format"]=np.where(c.category=="TV","TV","Film"); c["key"]=c.show_title.map(norm)+"|"+c.Format
R={}
R["Total Hours Viewed"]=int(g.weekly_hours_viewed.sum())
R["Total Views"]=int(g.weekly_views.sum())
R["Titles Charted"]=int(g.key.nunique())
R["Hours per Title"]=R["Total Hours Viewed"]/R["Titles Charted"]
R["No.1 Weeks"]=int((g.weekly_rank==1).sum())
R["Non-English Share of Hours"]=g[g.Language=="Non-English"].weekly_hours_viewed.sum()/g.weekly_hours_viewed.sum()
R["Avg Weeks in Top 10"]=g.groupby("key").cumulative_weeks_in_top_10.max().mean()
R["Countries Reached"]=int(c.country_iso2.nunique())
R["Avg Country Reach per Title"]=c.groupby("key").country_iso2.nunique().mean()
R["Country Chart Entries"]=int(len(c)); R["Rank Points"]=int((11-c.weekly_rank).sum())
y=g.groupby(g.week.dt.year).weekly_hours_viewed.sum()
R["Hours by year"]={int(k):int(v) for k,v in y.items()}
R["Hours YoY % by year"]={int(k):(y[k]-y[k-1])/y[k-1] for k in y.index if k-1 in y.index}
ne=g[g.Language=="Non-English"].groupby(g.week.dt.year).weekly_hours_viewed.sum()/y
R["Non-English share by year"]={int(k):float(v) for k,v in ne.items()}
R["Hours 2025 YTD to 30 Jun"]=int(g[(g.week>="2025-01-01")&(g.week<="2025-06-30")].weekly_hours_viewed.sum())
R["Hours last 28 days to 31 Dec 2025"]=int(g[(g.week>"2025-12-03")&(g.week<="2025-12-31")].weekly_hours_viewed.sum())
f=f"{D}/Games dataset/games.csv"
with open(f,encoding="utf-8") as fh: hdr=next(csv.reader(fh))
n=[];[n.extend(["Discount","DLC count"]) if h=="DiscountDLC count" else n.append(h) for h in hdr]
s=pd.read_csv(f,header=None,skiprows=1,names=n,dtype=str,keep_default_na=False,usecols=["AppID","Name","Release date","Price","Positive","Negative","Estimated owners"])
s["rd"]=pd.to_datetime(s["Release date"],format="mixed",errors="coerce"); s=s[(s.Name!="")&(s.rd<="2025-12-31")].drop_duplicates("AppID")
for k in ["Price","Positive","Negative"]: s[k]=pd.to_numeric(s[k])
own=s["Estimated owners"].str.split(" - ",expand=True).astype(float).mean(axis=1)
R["Steam Games Released"]=int(len(s)); R["Steam Positive Review Ratio"]=s.Positive.sum()/(s.Positive.sum()+s.Negative.sum())
R["Steam Estimated Owners"]=float(own.sum()); R["Steam Median Price"]=float(s.Price.median()); R["Steam Free-to-Play Share"]=float((s.Price==0).mean())
sy=s.groupby(s.rd.dt.year).size(); R["Steam releases YoY % by year"]={int(k):(sy[k]-sy[k-1])/sy[k-1] for k in range(2021,2026)}
sp=s[s.rd>="2021-07-01"]; R["Steam (study period) games"]=int(len(sp)); R["Steam (study period) positive ratio"]=sp.Positive.sum()/(sp.Positive.sum()+sp.Negative.sum())
print(json.dumps(R,indent=1,default=float))
json.dump(R,open(os.path.join(os.path.dirname(__file__),"..","measure_validation_python.json"),"w"),indent=1,default=float)
