"""15-minute data for US small and mid caps ($1bn to $15bn, Yahoo screen saved in data/reference/small_mid_screen.csv),
rulebook filters applied: profitable, price over $5, over $10m traded a day. Names already in the first download are skipped."""
import pickle, time, pandas as pd, yfinance as yf
from tradebot.data import yahoo
s=pd.read_csv('data/reference/small_mid_screen.csv')
have=set(pickle.load(open('data/cache/intra.pkl','rb'))['C'].columns)
s=s[~s.symbol.str.contains(r'[-.^]')&(s.epsTrailingTwelveMonths>0)&(s.regularMarketPrice>5)&(s.regularMarketPrice*s.averageDailyVolume3Month>10e6)&~s.symbol.isin(have|{'TJX'})]
syms=sorted(s.symbol); print(len(syms),'symbols',flush=True)
frames={f:[] for f in yahoo.FIELDS}
for i in range(0,len(syms),40):
    chunk=syms[i:i+40]
    for a in range(4):
        try: df=yf.download(chunk,period='60d',interval='15m',auto_adjust=True,progress=False,threads=True,group_by='column'); break
        except Exception as e: time.sleep(5*(a+1))
    else: continue
    for f in yahoo.FIELDS: frames[f].append(df[f].dropna(axis=1,how='all'))
    print(i,df['Close'].dropna(axis=1,how='all').shape,flush=True); time.sleep(1)
out={f:pd.concat(frames[f],axis=1).sort_index() for f in yahoo.FIELDS}
pickle.dump({'data':out,'meta':s.set_index('symbol')},open('data/cache/intraday15_smallmid.pkl','wb')); print(out['Close'].shape,out['Close'].index[0],out['Close'].index[-1])
