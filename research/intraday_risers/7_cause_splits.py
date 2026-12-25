import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd, json, sys
D=WORK+""
ev=pd.read_parquet(D+"events.parquet")
ev=ev[ev.cdv>=2.5e5].replace([np.inf,-np.inf],np.nan)
ev["cost"]=np.minimum(ev.spread_bps,300)/1e4+(ev.cost-ev.spread_bps/1e4)            # at least $250k traded by the trigger (known at the time)
ev["net30"]=ev.f30-ev.cost; ev["net60"]=ev.f60-ev.cost; ev["netc"]=ev.fclose-ev.cost; ev["net15"]=ev.f15-ev.cost
ev["sh30"]=-ev.f30-ev.cost; ev["shc"]=-ev.fclose-ev.cost
def tstat(x,day):
    d=x.groupby(day).mean()
    return d.mean()/(d.std(ddof=1)/np.sqrt(len(d))) if len(d)>2 else np.nan
def row(g):
    w=lambda x: x.clip(-0.5,1.0)
    dm=lambda x: 100*x.groupby(g.day).mean().mean()      # average of daily averages: every day counts once
    return pd.Series({"n":len(g),"days":g.day.nunique(),"g15":dm(w(g.f15)),"g30":dm(w(g.f30)),"g60":dm(w(g.f60)),"gcl":dm(w(g.fclose)),
        "tg30":tstat(w(g.f30),g.day),"tg60":tstat(w(g.f60),g.day),"tgcl":tstat(w(g.fclose),g.day),"cost":100*g.cost.mean(),"net60":dm(w(g.f60)-g.cost),"netcl":dm(w(g.fclose)-g.cost),
        "sh60":dm(-w(g.f60)-g.cost),"up5":(g.mfe60>=0.05).mean(),"dn5":(g.mae60<=-0.05).mean()})
pd.set_option("display.width",250); pd.set_option("display.max_columns",30); pd.set_option("display.max_rows",400)
des=ev[ev.day<"2026-03-01"]; hol=ev[ev.day>="2026-03-01"]
print("events",len(ev),"design",len(des),"holdout",len(hol))
print(ev.groupby("X").apply(row).round(2))
X=float(sys.argv[1]) if len(sys.argv)>1 else 0.10
d=des[des.X==X]
def split(col,bins=None,q=5,data=d):
    x=data[col]
    b=pd.cut(x,bins) if bins is not None else pd.qcut(x,q,duplicates="drop")
    print("\n==",col); print(data.groupby(b,observed=True).apply(row).round(2))
split("k",[-1,5,15,30,60,120,240,390])
split("gap",[-1,-0.05,-0.01,0.01,0.05,0.10,0.25,5])
for col in ("price","adv","cdv","relvol","pace","speed","r1","r5","r15","low_vs_open","vwap_dist","bar_share","vol5_share","active","tsize","slip","spread_bps","ret1","ret5","ret20","ret60","hi252","relvol_prev","rise_prev","vol20","rises20"):
    split(col)
n=ev[(ev.X==X)&(ev.day>="2026-04-29")].copy()
n["cause"]=np.select([n.news_intraday&(n.news_age<=30),n.news_intraday,n.news,n.k8],["news <30m","news today","news overnight","8-K only"],"none")
print("\n== cause (29 Apr-16 Dec 2026)"); print(n.groupby("cause").apply(row).round(2))
