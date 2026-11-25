import pandas as pd, numpy as np, glob, os, sys, datetime as dt
from engine import run
from concurrent.futures import ProcessPoolExecutor
MODE=sys.argv[1] if len(sys.argv)>1 else 'recent'   # recent = 25 Nov 2024-24 Nov 2026, full = 2016-2026
OUT='trades_'+MODE; os.makedirs(OUT,exist_ok=True)
def part(f):
    z=np.load(f)
    return pd.DataFrame(dict(d=z['date'],bar=z['bar'],open=z['o'],high=z['h'],low=z['l'],close=z['c'],volume=z['v']))
def load(sym):
    if os.path.exists(f'bars5/{sym}.npz'): df=part(f'bars5/{sym}.npz')
    else:
        ps=[part(f'seg/{p}/{sym}.npz') for p in (['recent'] if MODE=='recent' else ['old','recent']) if os.path.exists(f'seg/{p}/{sym}.npz')]
        df=pd.concat(ps) if ps else pd.DataFrame()
    if MODE=='recent' and len(df): df=df[df.d>=20241125]
    if len(df)==0: return None
    df=df.drop_duplicates(['d','bar']).sort_values(['d','bar'])
    n=df.groupby('d').bar.transform('size'); df=df[n==78]
    df['date']=pd.to_datetime(df.d.astype(str)).dt.date
    return df
def one(sym):
    out=f'{OUT}/{sym}.pkl'
    if os.path.exists(out): return sym
    df=load(sym)
    if df is None or df.date.nunique()<30: pd.DataFrame().to_pickle(out); return sym
    t,n=run(df); t['symbol']=sym
    # liquidity: 20-day average dollar volume known before the day (for tie-breaks/filter)
    dv=(df.close*df.volume).groupby(df.date).sum(); adv=dv.rolling(20).mean().shift(1)
    px=df.groupby('date').close.last().shift(1)
    if len(t): t['adv']=t.date.map(adv); t['prev_close']=t.date.map(px)
    t.to_pickle(out); return sym
if __name__=='__main__':
    fs=sorted({os.path.basename(f)[:-4] for f in glob.glob('bars5/*.npz')+glob.glob('seg/recent/*.npz')})
    with ProcessPoolExecutor(3) as ex:
        for s in ex.map(one,fs): pass
    print('done',len(fs))
