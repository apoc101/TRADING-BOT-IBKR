import pandas as pd, numpy as np
R=pd.read_pickle('/tmp/of/work/exec.pkl')
rng=np.random.default_rng(1)
D=['2026-12-09','2026-12-10','2026-12-11','2026-12-14']
out=[]
for band,x in R.groupby('band'):
    P=np.stack(x.ask_path.values)
    for k in ['P0_now','P1_wait_buyers','P2_skip_sellers','P3_spread_normal','P4_combo','P5_wait_full']:
        pol=x[k].values; dl=x[k+'_delay'].values
        ctl=[]
        for rep in range(20):
            sd=rng.permutation(dl); ctl.append(P[np.arange(len(x)),sd])
        ctl=np.mean(ctl,0)
        diff=pol-ctl
        dm=pd.Series(diff).groupby(x.date.values).mean()
        dd=pd.Series(pol-x.P0_now.values).groupby(x.date.values).mean()
        out.append(dict(band=band,policy=k,n=len(x),cost_bps=pol.mean(),vs_now=(pol-x.P0_now.values).mean(),
            vs_random_wait=diff.mean(),days_better=f"{(dm<0).sum()}/{len(dm)}",t_days=dm.mean()/dm.std()*np.sqrt(len(dm)),
            des=diff[np.isin(x.date,D)].mean(),chk=diff[~np.isin(x.date,D)].mean(),avg_delay=dl.mean(),
            vs_now_days=f"{(dd<0).sum()}/{len(dd)}"))
O=pd.DataFrame(out).round(1); pd.set_option('display.width',250); print(O.to_string())
print(R.groupby('band').size())
