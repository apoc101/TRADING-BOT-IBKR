import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
"""Liquid stocks ($50m+/day, $5+) with Alpaca news during regular hours. Event = the minute a news item became
available to us (the feed posts in batches near :01 and :31). Known at that minute: the move over the 30 minutes
before (the market's reaction). Trade enters at the next bar's open. Control = the same kind of 30-minute move on the
same stock-days at batch times with no news yet that day."""
import glob, os, sys, numpy as np, pandas as pd
sys.path.insert(0,"/home/user/trading-bot-ibkr/src")
from tradebot.newslab import tags as T
D=WORK+""; B="/mnt/project-files/intraday-risers/news_liquid_1min/"
def fee(px,stake=600.0):
    sh=np.maximum(1.0,np.floor(stake/px)); val=sh*px
    return (np.minimum(np.maximum(0.35,0.0035*sh),0.01*val)+0.0032*sh)/val
SPREAD_COEF=(11.89092653,0.07239949,-0.32155773,-0.19047288,-0.14069773)
ld=pd.read_parquet(D+"liq_days.parquet"); meta=ld.set_index(["day","symbol"])[["adv","pc"]]
nw=pd.read_parquet(D+"news_all.parquet")
ts=nw.ts.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
nw["day"]=ts.dt.strftime("%Y-%m-%d"); nw["m"]=ts.dt.hour*60+ts.dt.minute-570
nw=nw[(nw.m>=-1050)&(nw.m<390)]                      # since the prior 16:00 (same calendar day or evening before handled below)
nw["tag"]=[T.tag_title(h) for h in nw.headline]; nw["dir"]=[T.direction(h) for h in nw.headline]
byday={k:g for k,g in nw.groupby("day")}
# daily panel for next-day legs
S="/mnt/project-files/autolab/cache/"
ix=np.load(S+"panel-2026-12-16-index.npz",allow_pickle=True); dates=pd.to_datetime(ix["dates"]); syms=list(ix["symbols"])
a=int(np.flatnonzero(dates>=pd.Timestamp("2026-04-01"))[0])
cl=pd.DataFrame(np.load(S+"panel-2026-12-16-close.npz")["a"][a:],index=dates[a:],columns=syms)
n1=(cl.shift(-1)/cl-1); n3=(cl.shift(-3)/cl-1)
rows=[]
BATCH=[m for m in range(31,361,30)]   # 10:01 ... 15:31 style batches land at minute 31,61,...; news minutes are mapped to the next bar anyway
for f in sorted(glob.glob(B+"*.parquet")):
    day=os.path.basename(f)[:10]
    b=pd.read_parquet(f); t=b["t"].dt.tz_convert("America/New_York")
    b["k"]=(t.dt.hour*60+t.dt.minute-570).to_numpy(); b=b[(b.k>=0)&(b.k<390)]
    nd=byday.get(day)
    if nd is None: continue
    nmap={s:g for s,g in nd.groupby("symbol")}
    last=int(b.k.max())
    for sym,g in b.groupby("symbol"):
        if (day,sym) not in meta.index or sym not in nmap: continue
        adv,pc=meta.loc[(day,sym)].to_numpy(float)
        g=g.set_index("k"); full=g.reindex(range(390))
        c=full["c"].ffill().to_numpy(); o=full["o"].to_numpy(); v=full["v"].fillna(0).to_numpy()
        if not np.isfinite(c[5]): continue
        cdv=np.cumsum(v*np.nan_to_num(c))
        news=nmap[sym]; news_rth=news[(news.m>=5)&(news.m<=360)].sort_values("m")
        first_news=int(news.m.min())
        def event(m,kind,tag="",dr="",nitems=0):
            if m+1>last-5 or not np.isfinite(c[m]) or m<30: return
            j=m+1; px=o[j] if np.isfinite(o[j]) else c[j]
            if not np.isfinite(px) or px<5: return
            r30=c[m]/c[m-30]-1; rday=c[m]/pc-1
            rv30=(cdv[m]-cdv[m-30])/(adv*30/390)
            sp=min(np.exp(SPREAD_COEF[0]+SPREAD_COEF[1]*np.log(px)+SPREAD_COEF[2]*np.log(adv)+SPREAD_COEF[3]*np.log1p(cdv[m])+SPREAD_COEF[4]*np.log1p(j)),300)
            cst=sp/1e4+2*float(fee(px))
            di=cl.index.get_indexer([pd.Timestamp(day)])[0]; ci=cl.columns.get_indexer([sym])[0]
            x1=n1.iat[di,ci] if di>=0 and ci>=0 else np.nan; x3=n3.iat[di,ci] if di>=0 and ci>=0 else np.nan
            fc=c[last]/px-1
            rows.append((day,sym,kind,m,tag,dr,nitems,r30,rday,rv30,adv,px,sp,cst,c[min(j+30,last)]/px-1,c[min(j+60,last)]/px-1,fc,(1+fc)*(1+x1)-1,(1+fc)*(1+x3)-1))
        seen=set()
        for m,grp in news_rth.groupby("m"):
            mm=int(m)
            if mm//30 in seen: continue
            seen.add(mm//30)
            tg=T.best_tag(list(grp.tag)) if hasattr(T,"best_tag") else grp.tag.iloc[0]
            dr=next((d for d in grp["dir"] if d),"")
            event(mm,"news",tg,dr,len(grp))
        # control: batch minutes before any news for this stock since the prior close
        for m in BATCH:
            if m<first_news-5 and first_news>=5: event(m,"control")
ev=pd.DataFrame(rows,columns=["day","symbol","kind","m","tag","dir","n","r30","rday","rv30","adv","px","spread_bps","cost","f30","f60","fclose","f1d","f3d"])
ev.to_parquet(D+"newsliq_events.parquet"); print(ev.groupby("kind").size()); print(ev[["r30","rv30","spread_bps","cost"]].describe().round(4))
