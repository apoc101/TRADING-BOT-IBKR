# Early (descriptive) tape read on paper-log server/orderflow_pool/backfill/*.parquet, downloaded to /tmp/ofpool/backfill.
# Long after extreme-flow minutes (past-only quantiles within each name-day), next 15 min. Not a gated test.
# Needs the 'pick' column (gap = known at 09:30) from recorder PR 100 before returns mean anything.
import pandas as pd, numpy as np, glob, sys
b=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('/tmp/ofpool/backfill/*.parquet'))]).sort_values(['date','symbol','bar'])
out=[]
for sig in ['ofi_norm','trade_imb','speed']:
  for side,q in [('low',0.2),('high',0.8)]:
    rows=[]
    for (d,s),g in b.groupby(['date','symbol']):
      x=g[sig].to_numpy(); y=g['fwd_15'].to_numpy()
      for i in range(10,len(g)-15):   # need 10 past bars; expanding quantile, past only
        past=x[:i]; past=past[np.isfinite(past)]
        if len(past)<10 or not np.isfinite(x[i]) or not np.isfinite(y[i]): continue
        thr=np.quantile(past,q)
        if (side=='low' and x[i]<=thr) or (side=='high' and x[i]>=thr):
          rows.append((d,s,y[i]))
    r=pd.DataFrame(rows,columns=['date','sym','f15'])
    # one trade per 15 min per name: take every 15th signal bar per name-day (non-overlap approx)
    r=r[r.groupby(['date','sym']).cumcount()%15==0]
    byd=r.groupby('date').f15.mean()
    base=b.groupby('date').fwd_15.mean()
    out.append(dict(signal=sig,side=side,trades=len(r),gross=r.f15.mean()*100,base_all_minutes=b.fwd_15.mean()*100,
      t_dates=byd.mean()/byd.std(ddof=1)*np.sqrt(len(byd)), dates_pos=int((byd>0).sum()), n_dates=len(byd),
      excess_vs_day=(byd-base.reindex(byd.index)).mean()*100))
print(pd.DataFrame(out).round(3).to_string())
