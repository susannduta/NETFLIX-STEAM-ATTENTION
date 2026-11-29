import pandas as pd, numpy as np, json, sys, csv
D = sys.argv[1]; OUT = sys.argv[2]; which = sys.argv[3]
NULLS = ["", "\\N", "N/A", "NA", "null", "None"]
def prof_df_chunks(reader, keycol=None, datecols=(), numcols=()):
    rows=0; nulls=None; cols=None; dist={}; mins={}; maxs={}; keys=set(); dup=0
    for ch in reader:
        if cols is None:
            cols=list(ch.columns); nulls=pd.Series(0,index=cols)
        rows+=len(ch)
        nulls+=ch.isna().sum()
        for c in cols:
            if c in datecols or c in numcols:
                s = pd.to_datetime(ch[c],errors='coerce') if c in datecols else pd.to_numeric(ch[c],errors='coerce')
                if s.notna().any():
                    mn,mx=s.min(),s.max()
                    mins[c]=mn if c not in mins else min(mins[c],mn)
                    maxs[c]=mx if c not in maxs else max(maxs[c],mx)
            if c==keycol:
                for k in ch[c]:
                    if k in keys: dup+=1
                    else: keys.add(k)
    return dict(rows=rows, columns=len(cols), nulls={c:int(v) for c,v in nulls.items()},
                min={c:str(v) for c,v in mins.items()}, max={c:str(v) for c,v in maxs.items()},
                key=keycol, duplicate_keys=dup)
res={}
if which=="netflix":
    g=pd.read_csv(f"{D}/Netflix dataset/all-weeks-global.csv", na_values=NULLS, keep_default_na=False, encoding="utf-8-sig")
    c=pd.read_csv(f"{D}/Netflix dataset/all-weeks-countries.csv", na_values=NULLS, keep_default_na=False, encoding="utf-8-sig")
    t=pd.read_csv(f"{D}/Netflix dataset/netflix_titles.csv", na_values=NULLS, keep_default_na=False)
    for name,df,key,dc in [("all-weeks-global",g,["week","category","weekly_rank"],["week"]),
                           ("all-weeks-countries",c,["country_iso2","week","category","weekly_rank"],["week"]),
                           ("netflix_titles",t,["show_id"],[])]:
        p=dict(rows=len(df),columns=df.shape[1],dtypes={k:str(v) for k,v in df.dtypes.items()},
               nulls={k:int(v) for k,v in df.isna().sum().items()},
               distinct={k:int(v) for k,v in df.nunique().items()},
               duplicate_full_rows=int(df.duplicated().sum()),
               duplicate_keys=int(df.duplicated(subset=key).sum()), key=key)
        for d in dc:
            w=pd.to_datetime(df[d]); p["date_min"]=str(w.min().date()); p["date_max"]=str(w.max().date())
            p["rows_in_study_period"]=int(((w>="2021-07-01")&(w<="2025-12-31")).sum())
        num=df.select_dtypes("number")
        p["numeric_summary"]={k:{s:float(v) for s,v in num[k].describe().items()} for k in num.columns}
        if "category" in df: p["category_values"]=df["category"].value_counts().to_dict()
        if name=="netflix_titles":
            p["type_values"]=df["type"].value_counts().to_dict()
            da=pd.to_datetime(df["date_added"].str.strip(),errors="coerce"); p["date_added_min"]=str(da.min().date()); p["date_added_max"]=str(da.max().date())
            p["release_year_min"]=int(df.release_year.min()); p["release_year_max"]=int(df.release_year.max())
            p["rating_values"]=df["rating"].value_counts().to_dict()
        if name=="all-weeks-countries": p["countries"]=int(df.country_name.nunique())
        res[name]=p
elif which=="games":
    f=f"{D}/Games dataset/games.csv"
    with open(f,encoding="utf-8") as fh: hdr=next(csv.reader(fh))
    fixed=[]
    for h in hdr:
        if h=="DiscountDLC count": fixed+=["Discount","DLC count"]
        else: fixed.append(h)
    r=pd.read_csv(f,header=None,skiprows=1,names=fixed,na_values=NULLS,keep_default_na=False,chunksize=20000,
        usecols=lambda x: x not in ("About the game","Screenshots","Movies","Header image","Reviews","Notes"))
    rows=0; nulls=None; keys=set(); dup=0; rd=[]; genres={}; price=[]; pos=0; neg=0; owners={}
    for ch in r:
        rows+=len(ch); nulls = ch.isna().sum() if nulls is None else nulls+ch.isna().sum()
        for k in ch.AppID:
            if k in keys: dup+=1
            else: keys.add(k)
        rd.append(pd.to_datetime(ch["Release date"],errors="coerce",format="mixed"))
        for gs in ch["Genres"].dropna():
            for gg in str(gs).split(","): genres[gg]=genres.get(gg,0)+1
        price.append(pd.to_numeric(ch.Price,errors="coerce"))
        for o,n in ch["Estimated owners"].value_counts().items(): owners[o]=owners.get(o,0)+int(n)
    rdd=pd.concat(rd); pr=pd.concat(price)
    res["games"]=dict(header_columns=len(hdr),data_columns=len(fixed),rows=rows,
        nulls={k:int(v) for k,v in nulls.items()},duplicate_keys=dup,
        release_min=str(rdd.min().date()),release_max=str(rdd.max().date()),release_unparsed=int(rdd.isna().sum()),
        released_in_study_period=int(((rdd>="2021-07-01")&(rdd<="2025-12-31")).sum()),
        genres=dict(sorted(genres.items(),key=lambda x:-x[1])),owners=owners,
        price={s:float(v) for s,v in pr.describe().items()},free_games=int((pr==0).sum()))
elif which=="imdb":
    b=pd.read_csv(f"{D}/IMDb/title.basics.tsv",sep="\t",na_values=["\\N"],keep_default_na=False,quoting=3,dtype=str,chunksize=500000)
    rows=0;nulls=None;types={};adult=0;keep=0;yrs={}
    for ch in b:
        rows+=len(ch); nulls = ch.isna().sum() if nulls is None else nulls+ch.isna().sum()
        for k,v in ch.titleType.value_counts().items(): types[k]=types.get(k,0)+int(v)
        adult+=int((ch.isAdult=="1").sum())
    res["title.basics"]=dict(rows=rows,columns=9,nulls={k:int(v) for k,v in nulls.items()},titleType=types,adult=adult)
    rt=pd.read_csv(f"{D}/IMDb/title.ratings.tsv",sep="\t")
    res["title.ratings"]=dict(rows=len(rt),columns=3,nulls={k:int(v) for k,v in rt.isna().sum().items()},
        duplicate_keys=int(rt.tconst.duplicated().sum()),
        averageRating={s:float(v) for s,v in rt.averageRating.describe().items()},
        numVotes={s:float(v) for s,v in rt.numVotes.describe().items()})
elif which=="akas":
    a=pd.read_csv(f"{D}/IMDb/title.akas.tsv",sep="\t",na_values=["\\N"],keep_default_na=False,quoting=3,dtype=str,chunksize=1000000,usecols=["titleId","region","language","types"])
    rows=0;nulls=None;ids=0;last=None
    for ch in a:
        rows+=len(ch); nulls = ch.isna().sum() if nulls is None else nulls+ch.isna().sum()
    res["title.akas"]=dict(rows=rows,columns=8,nulls_profiled={k:int(v) for k,v in nulls.items()})
json.dump(res,open(OUT,"w"),indent=1,default=str)
print("done",which)
