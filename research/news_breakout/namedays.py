import pandas as pd,glob,json,numpy as np
D="/mnt/project-files/backtesting-data/2026-12-04 news history/alpaca_news/"
n=pd.concat([pd.read_csv(f,usecols=['id','created_at','symbols','headline']) for f in sorted(glob.glob(D+'news_*.csv.gz'))],ignore_index=True)
n=n.dropna(subset=['symbols']); n['nsym']=n.symbols.str.count(',')+1
n=n[n.nsym<=2]                      # single-stock (or pair) stories only
n=n.assign(symbol=n.symbols.str.split(',')).explode('symbol')
n['t']=pd.to_datetime(n.created_at,utc=True).dt.tz_convert('America/New_York')
el=pd.read_pickle('elig.pkl'); days=el.index
# session day the item belongs to: after 15:30 ET -> next session
cut=n.t.dt.normalize().dt.tz_localize(None)+pd.to_timedelta((n.t.dt.hour*60+n.t.dt.minute>=930).astype(int),unit='D')
pos=np.searchsorted(days.values,cut.values.astype('datetime64[ns]'))
n=n[pos<len(days)].copy(); n['day']=days[pos[pos<len(days)]]
# only news from the prior close onward (drop items older than prev session 16:00, e.g. weekend items are kept: they map to Monday)
n=n[n.symbol.isin(el.columns)]
ok=el.stack(); ok=ok[ok]; ok.index.names=['day','symbol']
n=n.merge(ok.rename('el').reset_index(),on=['day','symbol'])
g=n.groupby(['day','symbol']).agg(first_news=('t','min'),last_news=('t','max'),n_news=('id','size'),headline=('headline','first')).reset_index()
adv=pd.read_pickle('adv.pkl').stack().rename('adv'); pc=pd.read_pickle('pc.pkl').stack().rename('pc'); adv.index.names=pc.index.names=['day','symbol']
g=g.join(adv,on=['day','symbol']).join(pc,on=['day','symbol'])
g.to_pickle('namedays.pkl'); n[['day','symbol','t','headline']].to_pickle('news_items.pkl')
print(len(g), g.groupby('day').size().describe().round(0).to_dict(), g.day.min(), g.day.max())
