import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd, sys
D=WORK+""; ev=pd.read_parquet(D+"f_events.parquet")
w=lambda x:x.clip(-0.5,1.0)
def t(x,day):
    d=x.groupby(day).mean(); return d.mean()/(d.std(ddof=1)/np.sqrt(len(d))) if len(d)>2 else np.nan
def row(g):
    dm=lambda x:100*x.groupby(g.day).mean().mean()
    return pd.Series({"n":len(g),"days":g.day.nunique(),"g15":dm(w(g.f15)),"g30":dm(w(g.f30)),"g60":dm(w(g.f60)),"gcl":dm(w(g.fclose)),"gon":dm(w(g.fon)),"g1d":dm(w(g.f1d)),"g3d":dm(w(g.f3d)),
      "t60":t(w(g.f60),g.day),"tcl":t(w(g.fclose),g.day),"t1d":t(w(g.f1d).dropna(),g.day[g.f1d.notna()]),"cost":100*g.cost.mean(),"net60":dm(w(g.f60)-g.cost),"netcl":dm(w(g.fclose)-g.cost),"net1d":dm(w(g.f1d)-g.cost),"up5":(g.mfe60>=.05).mean(),"dn5":(g.mae60<=-.05).mean()})
pd.set_option("display.width",280); pd.set_option("display.max_columns",40)
ev["per"]=np.where(ev.day<"2026-03-01","design","holdout")
print(ev.groupby(["X","per"]).apply(row).round(2).to_string())
X=float(sys.argv[1]) if len(sys.argv)>1 else 0.10
d=ev[(ev.X==X)&(ev.per=="design")]
def split(col,bins=None,q=5):
    b=pd.cut(d[col],bins) if bins is not None else pd.qcut(d[col],q,duplicates="drop")
    print("\n==",col); print(d.groupby(b,observed=True).apply(row).round(2).to_string())
split("k",[-1,5,15,30,60,120,240,390]); split("gap",[-1,-0.25,-0.10,-0.01,0.01,0.05,0.10,0.25,5])
for c in ("price","adv","pace","speed","r5","r15","high_vs_open","vwap_dist","vol5_share","ret1","ret5","ret20","hi252","rise_prev","rises20","spread_bps"): split(c)
n=ev[(ev.X==X)&(ev.day>="2026-04-29")].copy()
n["cause"]=np.select([n.news_intraday,n.news,n.k8],["news same day","news overnight","SEC filing only"],"none")
print("\n== cause"); print(n.groupby("cause").apply(row).round(2).to_string())
