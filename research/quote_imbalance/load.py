import pandas as pd, numpy as np, glob
DAYS=['2026-12-09','2026-12-10','2026-12-11','2026-12-14','2026-12-15']
def load():
    l1=pd.concat([pd.read_parquet(f'data/live_l1/{d}.parquet') for d in DAYS],ignore_index=True)
    l2=pd.concat([pd.read_parquet(f'data/live/{d}.parquet') for d in DAYS],ignore_index=True)
    keep=['date','bar','symbol','bid_depth5','ask_depth5','depth_imb5','depth_imb10','book_levels','qspread_bps','vwap','avg_size','max_speed']
    df=l1.merge(l2[keep],on=['date','bar','symbol'],how='left')
    for c in df.columns:
        if df[c].dtype==np.float32: df[c]=df[c].astype(float)
    t=pd.to_datetime(df.bar,utc=True).dt.tz_convert('America/New_York')
    df['mins']=t.dt.hour*60+t.dt.minute
    df['rth']=(df.mins>=570)&(df.mins<960)
    df['hot']=df.depth_imb5.notna()
    df=df.sort_values(['symbol','date','bar']).reset_index(drop=True)
    g=df.groupby(['symbol','date'])
    # spread at future bars (exit cost) aligned to fwd horizons on bar grid approx by row shift
    for h in (1,5,15):
        df[f'spr_{h}']=g.spread_bps.shift(-h)
        df[f'bar_{h}']=g.bar.shift(-h)
    # dollar volume per name-day RTH
    df['dv']=df.mid*df.volume
    dv=df[df.rth].groupby(['symbol','date']).dv.sum().rename('day_dv')
    df=df.join(dv,on=['symbol','date'])
    return df
