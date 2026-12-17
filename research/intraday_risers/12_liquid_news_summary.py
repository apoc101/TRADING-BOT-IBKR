import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd, sys
D=WORK+""
ev=pd.read_parquet(D+"newsliq_events.parquet").dropna(subset=["r30"])
per=sys.argv[1] if len(sys.argv)>1 else "design"
d=ev[ev.day<"2026-09-01"] if per=="design" else ev[ev.day>="2026-09-01"] if per=="holdout" else ev
def t(x,day):
    dd=x.groupby(day).mean(); return dd.mean()/(dd.std(ddof=1)/np.sqrt(len(dd))) if len(dd)>2 else np.nan
def row(g):
    return pd.Series({"n":len(g),"days":g.day.nunique(),"g30":100*g.f30.mean(),"g60":100*g.f60.mean(),"gcl":100*g.fclose.mean(),"g1d":100*g.f1d.mean(),"g3d":100*g.f3d.mean(),
      "t60":t(g.f60,g.day),"tcl":t(g.fclose,g.day),"t1d":t(g.f1d.dropna(),g.day[g.f1d.notna()]),"cost":100*g.cost.mean(),"netcl":100*(g.fclose-g.cost).mean(),"net1d":100*(g.f1d-g.cost).mean(),"win_cl":(g.fclose>g.cost).mean()})
pd.set_option("display.width",250); pd.set_option("display.max_columns",30)
bins=[-1,-0.03,-0.02,-0.01,-0.005,0.005,0.01,0.02,0.03,1]
for kind in ("news","control"):
    x=d[d.kind==kind]; print("\n==",per,kind,"by 30-minute move before"); print(x.groupby(pd.cut(x.r30,bins),observed=True).apply(row).round(2).to_string())
x=d[(d.kind=="news")&(d.r30>=0.01)]
print("\n== news, r30>=1%, by tag"); print(x.groupby("tag").apply(row).round(2).to_string())
print("\n== news, r30>=1%, by volume in the window (x normal)"); print(x.groupby(pd.cut(x.rv30,[0,1,2,4,100]),observed=True).apply(row).round(2).to_string())
print("\n== news, r30>=1%, by time"); print(x.groupby(pd.cut(x.m,[0,60,120,240,390]),observed=True).apply(row).round(2).to_string())
x=d[(d.kind=="control")&(d.r30>=0.01)]
print("\n== control, r30>=1%, by volume"); print(x.groupby(pd.cut(x.rv30,[0,1,2,4,100]),observed=True).apply(row).round(2).to_string())
