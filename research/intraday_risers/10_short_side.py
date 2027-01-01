import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd, sys
D=WORK+""
ev=pd.read_parquet(D+"events.parquet"); ev=ev[ev.cdv>=2.5e5].replace([np.inf,-np.inf],np.nan)
ev["cost"]=np.minimum(ev.spread_bps,300)/1e4+(ev.cost-ev.spread_bps/1e4)
for m in ("f30","f60","fclose"): ev["s"+m]=-ev[m]-ev.cost       # short, no cap on losses
def t(x,day):
    d=x.groupby(day).mean(); return d.mean()/(d.std(ddof=1)/np.sqrt(len(d))) if len(d)>2 else np.nan
def row(g):
    dm=lambda x: 100*x.groupby(g.day).mean().mean()
    return pd.Series({"n":len(g),"days":g.day.nunique(),"gross60":-100*g.f60.mean(),"grosscl":-100*g.fclose.mean(),"cost":100*g.cost.mean(),"net60":100*g.sf60.mean(),"netcl":100*g.sfclose.mean(),
      "net60_day":dm(g.sf60),"netcl_day":dm(g.sfclose),"t60":t(g.sf60,g.day),"tcl":t(g.sfclose,g.day),"win_cl":(g.sfclose>0).mean(),"worst":100*g.sfclose.min(),"sq20":(g.mfe60>=0.20).mean()})
pd.set_option("display.width",250); pd.set_option("display.max_columns",30)
X=float(sys.argv[1]); d=ev[(ev.X==X)&(ev.day<"2026-03-01")]
print("X",X,"design"); print(row(d).round(2).to_frame().T.to_string())
def split(col,bins=None,q=4):
    b=pd.cut(d[col],bins) if bins is not None else pd.qcut(d[col],q,duplicates="drop")
    print("\n==",col); print(d.groupby(b,observed=True).apply(row).round(2).to_string())
split("k",[-1,5,15,30,60,120,240,390]); split("gap",[-1,-0.01,0.05,0.15,0.4,10])
for c in ("price","adv","cdv","pace","speed","r5","vwap_dist","ret5","ret20","rises20","spread_bps","hi252"): split(c)
