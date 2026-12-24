from load import *
def grids():
    df=load()
    df=df[(df.mid>=1)&(df.spread_bps>0)&(df.spread_bps<2000)]
    out=[]
    for (s,d),x in df.groupby(['symbol','date']):
        x=x.set_index('bar')
        start=x.index.min(); end=x.index.max()
        idx=np.arange(start,end+1,60_000_000_000)
        y=x.reindex(idx)
        y['obs']=y.mid.notna()
        for c in ['mid','spread_bps']: y[c]=y[c].ffill()
        y['symbol']=s; y['date']=d
        t=pd.to_datetime(pd.Series(idx),utc=True).dt.tz_convert('America/New_York')
        y['mins']=(t.dt.hour*60+t.dt.minute).values
        y['day_dv']=x.day_dv.iloc[0]
        # med spread over prior 15 bars
        y['spr_med15']=y.spread_bps.rolling(15,min_periods=5).median().shift(1)
        y['l1_imb_prev']=y.l1_imb.shift(1)
        out.append(y.reset_index(names='bar'))
    return pd.concat(out,ignore_index=True)
if __name__=='__main__':
    g=grids(); g.to_pickle('grid.pkl'); print(g.shape)
