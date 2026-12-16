import pandas as pd,numpy as np,glob,os
nd=pd.read_pickle('namedays.pkl').set_index(['day','symbol'])
items=pd.read_pickle('news_items.pkl')
out=[]
for f in sorted(glob.glob('bars/*.parquet')):
    day=pd.Timestamp(os.path.basename(f)[:10]); b=pd.read_parquet(f)
    if b.empty: continue
    tn=b.t.dt.tz_convert('America/New_York'); b['mins']=tn.dt.hour*60+tn.dt.minute
    b=b[(b.mins>=570)&(b.mins<960)].sort_values(['symbol','t'])
    for s,x in b.groupby('symbol'):
        if (day,s) not in nd.index or len(x)<30: continue
        m=np.full(390,np.nan); v=np.zeros(390); hi=np.full(390,np.nan); lo=np.full(390,np.nan)
        i=x.mins.values-570; m[i]=x.c.values; v[i]=x.v.values; hi[i]=x.h.values; lo[i]=x.l.values
        obs=~np.isnan(m); c=pd.Series(m).ffill().values
        runmax=pd.Series(c).expanding(20).max().shift(1).values
        prev=np.roll(c,1); prevmax=np.roll(runmax,1)
        trig=obs&(c>runmax)&(prev<=prevmax)
        trig[:21]=False
        idx=np.flatnonzero(trig&(np.arange(390)>=5)&(np.arange(390)<385-15))
        if len(idx)==0: continue
        cv=np.cumsum(v); cdv=np.cumsum(v*np.nan_to_num(c)); first_news=nd.loc[(day,s),'first_news']
        fn_min=(first_news.hour*60+first_news.minute-570) if first_news.normalize().tz_localize(None)==day else -1
        op=c[np.flatnonzero(obs)[0]]
        v5=pd.Series(v).rolling(5).sum().values; v30=pd.Series(v).rolling(30,min_periods=10).sum().shift(5).values
        for k in idx:
            if k<fn_min: continue
            fw={h:(c[k+h]/c[k]-1 if k+h<390 else np.nan) for h in (5,15,30,60,120)}
            # path stats for stops/targets over next 120 bars (using highs/lows where observed)
            out.append(dict(day=day,symbol=s,k=int(k),px=c[k],open=op,ret_open=c[k]/op-1,cdv=cdv[k],nbars=int(obs[:k+1].sum()),
                            volsurge=v5[k]/(v30[k]/6) if v30[k]>0 else np.nan,range20=(np.nanmax(c[k-20:k])-np.nanmin(c[k-20:k]))/c[k],
                            nth=int(trig[:k+1].sum()),news_today=fn_min>=0,news_min=fn_min,close_eod=c[389],**{f'f{h}':x_ for h,x_ in fw.items()}))
T=pd.DataFrame(out); T.to_pickle('triggers.pkl'); print(len(T),T.day.nunique(),T.groupby('day').size().mean())
print(T[['px','cdv','ret_open','f30']].describe().T)
