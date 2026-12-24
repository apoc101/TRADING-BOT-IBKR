import pandas as pd, numpy as np
g=pd.read_pickle('/tmp/of/work/feat.pkl')
g=g[(g.tod>=570)&(g.tod<960)&(g.mid>=1)].sort_values(['symbol','date','bar']).reset_index(drop=True)
rng=np.random.default_rng(7)
W=10
res=[]
for (s,d),x in g.groupby(['symbol','date'],sort=False):
    mid=x.mid.values; spr=x.spread_bps.values; imb=x.l1_imb.values; tod=x.tod.values; med=x.spr_med30.values
    ask=mid*(1+spr/2e4); bid=mid*(1-spr/2e4)
    n=len(x)
    for t0 in range(0,n-W-1,5):
        if tod[t0]<575 or tod[t0]>930 or tod[t0+W]-tod[t0]!=W: continue
        if not np.isfinite(spr[t0]) or spr[t0]>200: continue
        ref=mid[t0]; band='tight<30' if spr[t0]<30 else 'mid30-100' if spr[t0]<100 else 'wide100-200'
        def first(cond):
            for j in range(t0,t0+W+1):
                if cond(j): return j
            return t0+W
        pols={'P0_now':t0,
              'P1_wait_buyers':first(lambda j: imb[j]>=0.3),
              'P2_skip_sellers':first(lambda j: imb[j]>-0.3),
              'P3_spread_normal':first(lambda j: np.isfinite(med[j]) and spr[j]<=med[j]),
              'P4_combo':first(lambda j: imb[j]>-0.3 and np.isfinite(med[j]) and spr[j]<=1.2*med[j]),
              'P5_wait_full':t0+W}
        r={'sym':s,'date':d,'band':band,'tod':tod[t0]}
        for k,j in pols.items():
            r[k]=(ask[j]/ref-1)*1e4; r[k+'_delay']=j-t0
            # random-delay control with same delay
            if k not in ('P0_now','P5_wait_full'):
                r[k+'_ctl']=(ask[t0+(j-t0)]/ref-1)*1e4  # placeholder replaced below
        # random control: draw a delay from 0..W uniformly matching each policy's delay distribution later
        r['ask_path']=((ask[t0:t0+W+1]/ref-1)*1e4).astype(np.float32)
        res.append(r)
R=pd.DataFrame(res); R.to_pickle('/tmp/of/work/exec.pkl'); print(len(R))
