"""2.5%-below-VWAP trade on (a) the first list split into calm and volatile names and (b) US small and mid caps.
Size by Yahoo market cap today (screen); volatility = average daily range over the previous 10 days."""
import pickle, time, numpy as np, pandas as pd, warnings, yfinance as yf, os
from yfinance import EquityQuery as Q
from tradebot.config import load_rulebook
from tradebot.data import yahoo
from tradebot.scoring.engine import build_panel
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
rules=load_rulebook()
X=pickle.load(open('data/cache/intra.pkl','rb')); Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,udays,crash=Y['dnum'],Y['udays'],Y['crash']
S=pickle.load(open('data/cache/intraday15_smallmid.pkl','rb')); sd=S['data']
# prepare the small/mid frames the same way as 2_prepare.py
O2,H2,L2,C2,V2=(sd[f].tz_convert('America/New_York').reindex(X['C'].index) for f in yahoo.FIELDS)
ok=[c for c in C2.columns if C2[c].notna().mean()>0.97]; O2,H2,L2,C2,V2=O2[ok],H2[ok],L2[ok],C2[ok],V2[ok].fillna(0)
day=X['day']; C2=C2.groupby(day.values).ffill(); tp=(H2+L2+C2)/3
vw2=(tp*V2).groupby(day.values).cumsum()/V2.groupby(day.values).cumsum().replace(0,np.nan)
adr2=(((H2.groupby(day.values).max()-L2.groupby(day.values).min())/C2.groupby(day.values).last()).rolling(10).mean().shift(1))
cols1=[c for c in X['C'].columns if X['group'][c]!='ETF' and c not in rules['universe']['excluded_symbols']]
O=pd.concat([X['O'][cols1],O2],axis=1); H=pd.concat([X['H'][cols1],H2],axis=1); L=pd.concat([X['L'][cols1],L2],axis=1); C=pd.concat([X['C'][cols1],C2],axis=1)
vwap=pd.concat([X['vwap'][cols1],vw2],axis=1); adr=pd.concat([X['adr'][cols1],adr2],axis=1); cols=list(C.columns); first_list=np.array([c in cols1 for c in cols])
print('stocks: first list',len(cols1),'small/mid added',len(ok))
# market caps
capf='data/reference/caps_screen.csv'
if not os.path.exists(capf):
    rows=[]
    for lo,hi in [(15e9,1e14)]:
        q=Q('and',[Q('eq',['region','us']),Q('btwn',['intradaymarketcap',lo,hi]),Q('is-in',['exchange','NMS','NYQ'])])
        for off in range(0,3000,250):
            for a in range(6):
                try: r=yf.screen(q,size=250,offset=off,sortField='intradaymarketcap',sortAsc=False); break
                except Exception: time.sleep(10*(a+1))
            if not r.get('quotes'): break
            rows+=r['quotes']; time.sleep(1)
    big=pd.DataFrame(rows)[['symbol','marketCap']]; sm=pd.read_csv('data/reference/small_mid_screen.csv')[['symbol','marketCap']]
    pd.concat([big,sm]).drop_duplicates('symbol').to_csv(capf,index=False)
cap=pd.read_csv(capf).set_index('symbol').marketCap.reindex(cols).to_numpy(float)/1e9
# daily data and evening score
dfile='data/cache/daily_smallmid.pkl'; d=pickle.load(open('data/cache/daily.pkl','rb'))
missing=[s for s in cols if s not in d['Close'].columns]
if os.path.exists(dfile): x=pickle.load(open(dfile,'rb'))
else:
    parts=[]
    for i in range(0,len(missing),100):
        parts.append(yf.download(missing[i:i+100],start='2014-01-01',auto_adjust=True,progress=False,group_by='column')); time.sleep(1)
    x={f:pd.concat([p_[f] for p_ in parts],axis=1) for f in yahoo.FIELDS}; pickle.dump(x,open(dfile,'wb'))
for f in yahoo.FIELDS:
    part=x[f][[c for c in x[f].columns if c not in d[f].columns]]; part.index=pd.to_datetime(part.index).tz_localize(None); d[f]=pd.concat([d[f],part],axis=1)
p=build_panel(d,rules); Cd=p.close; gain=(Cd/Cd.shift(63)-1+Cd/Cd.shift(126)-1)/2
cut=gain.where(p.eligible).quantile(2/3,axis=1); rel=(gain.ge(cut,axis=0))*15
score=(sum(v for k,v in p.checks.items() if k!='relative_strength')+rel).shift(1)
COST=0.0032; spy=X['stretch']['SPY'].to_numpy(); warm=np.isfinite(spy)
On,Hn,Ln=[z[cols].to_numpy(float) for z in (O,H,L)]; G=(C[cols]/vwap[cols]-1).to_numpy(float)*100; A=adr[cols].to_numpy(float)*100
ev=[]
for di in range(len(udays)):
    idx=np.where(dnum==di)[0]
    if not warm[idx].any(): continue
    sc=score.loc[pd.Timestamp(udays[di])].reindex(cols).to_numpy(float)
    cond=(G[idx]<=-2.5); cond[:3]=False; cond[22:]=False
    first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
    for j in np.where(first>=0)[0]:
        b=first[j]+1; pr=On[idx[b],j]
        if np.isfinite(pr) and np.isfinite(sc[j]): ev.append((di,j,On[idx[b:],j]/pr-1,Hn[idx[b:],j]/pr-1,Ln[idx[b:],j]/pr-1,sc[j],A[di,j],cap[j]))
def res(tp,sl,ratchet=False):
    out=[]
    for e in ev:
        o,h,l=e[2],e[3],e[4]; stop=-sl/100; lvl=None; t=tp/100
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            c=o[k+1]
            if lvl is None:
                if l[k]<=stop: r=min(stop,o[k]) if k>0 else stop; break
                if h[k]>=t:
                    if not ratchet: r=max(t,o[k]) if k>0 else t; break
                    if c<t: r=t; break
                    lvl=t+np.floor((c-t)/0.005+1e-9)*0.005
            else:
                if o[k]<=lvl: r=o[k]; break
                if l[k]<=lvl: r=lvl; break
                lvl=max(lvl,t+np.floor((c-t)/0.005+1e-9)*0.005)
        out.append(r)
    return np.array(out)
R={'tp15':res(1.5,4),'ratchet':res(1.5,4,True),'tp25':res(2.5,2.5),'tp5':res(5,2.5),'hold':res(99,99)}
E=pd.DataFrame(dict(day=[e[0] for e in ev],sym=[cols[e[1]] for e in ev],first=[first_list[e[1]] for e in ev],score=[e[5] for e in ev],adr=[e[6] for e in ev],cap=[e[7] for e in ev],**R))
E['crash']=crash[E.day.to_numpy()]; E.to_pickle('data/cache/smallmid_events.pkl')
E['band']=pd.cut(E.score,[-1,49,69,100],labels=['under 50','50-69','70+'])
E['vol']=pd.cut(E.adr,[0,2.5,4,6,100],labels=['calm (<2.5%)','medium (2.5-4%)','volatile (4-6%)','very volatile (6%+)'])
E['size']=pd.cut(E.cap,[0,5,15,50,1e6],labels=['small ($1-5bn)','mid ($5-15bn)','large ($15-50bn)','mega ($50bn+)'])
def tab(g,by):
    return g.groupby(by,observed=True).agg(trades=('tp15','size'),days=('day','nunique'),stocks=('sym','nunique'),before_fees=('tp15',lambda s:s.mean()*100),after_fees=('tp15',lambda s:(s.mean()-COST)*100),win=('tp15',lambda s:(s>COST).mean()*100),ratchet=('ratchet',lambda s:(s.mean()-COST)*100),tp25_sl25=('tp25',lambda s:(s.mean()-COST)*100),tp5_sl25=('tp5',lambda s:(s.mean()-COST)*100),hold_to_close=('hold',lambda s:(s.mean()-COST)*100)).round(2)
print('\n## everything, by score'); print(tab(E,'band').to_string())
print('\n## first list (S&P 500 + AI) by volatility, all scores'); print(tab(E[E['first']],'vol').to_string())
print('\n## first list by volatility, score 70+'); print(tab(E[E['first']&(E.score>=70)],'vol').to_string())
print('\n## all stocks by volatility, all scores'); print(tab(E,'vol').to_string())
print('\n## all stocks by volatility, 70+'); print(tab(E[E.score>=70],'vol').to_string())
print('\n## all stocks by size, all scores'); print(tab(E,'size').to_string())
print('\n## all stocks by size, 70+'); print(tab(E[E.score>=70],'size').to_string())
print('\n## small+mid only (<$15bn) by score'); print(tab(E[E.cap<15],'band').to_string())
print('\n## small+mid 70+ by volatility'); print(tab(E[(E.cap<15)&(E.score>=70)],'vol').to_string())
print('\n## 70+ before / during sell-off, small+mid vs large'); print(tab(E[E.score>=70].assign(g=lambda z:np.where(z.cap<15,'small+mid','large+mega')+np.where(z.crash,' during',' before')),'g').to_string())
print('\n## 70+ trades per day, small+mid:',sorted(E[(E.cap<15)&(E.score>=70)].groupby('day').size().tolist()))
print('cap missing',E.cap.isna().sum(),'of',len(E))
