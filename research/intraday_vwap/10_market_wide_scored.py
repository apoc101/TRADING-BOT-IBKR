"""2.5%-below-VWAP intraday buys across the whole market, split by the stock's rulebook score the evening before."""
import pickle, numpy as np, pandas as pd, warnings, yfinance as yf
from tradebot.config import load_rulebook
from tradebot.data import yahoo
from tradebot.scoring.engine import build_panel
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
rules=load_rulebook(); d=pickle.load(open('data/cache/daily.pkl','rb'))
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,S,group=[X[k] for k in 'O H L C vwap stretch group'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,udays,crash=Y['dnum'],Y['udays'],Y['crash']
cols=[c for c in C.columns if group[c]!='ETF' and c not in rules['universe']['excluded_symbols']]
missing=[s for s in cols if s not in d['Close'].columns]
if missing:
    x=yf.download(missing,start='2014-01-01',auto_adjust=True,progress=False,group_by='column')
    for f in yahoo.FIELDS:
        part=x[f]; part.index=pd.to_datetime(part.index).tz_localize(None); d[f]=pd.concat([d[f],part],axis=1)
p=build_panel(d,rules)
# score for every stock, including names outside the S&P 500 (relative strength measured against the S&P list)
Cd=p.close; gain=(Cd/Cd.shift(63)-1+Cd/Cd.shift(126)-1)/2
cut=gain.where(p.eligible).quantile(2/3,axis=1)
rel=(gain.ge(cut,axis=0))*15
score=sum(v for k,v in p.checks.items() if k!='relative_strength')+rel
score_prev=score.shift(1)   # known the evening before
COST=0.0032; TP=[1,1.5,2,2.5,3,4,5,None]; SL=[1.5,2.5,4,None]
spy=S['SPY'].to_numpy(); warm=np.isfinite(spy)
On,Hn,Ln=[x[cols].to_numpy(float) for x in (O,H,L)]; G=(C[cols]/vwap[cols]-1).to_numpy(float)*100
def signals(market_filter):
    ev=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if not warm[idx].any(): continue
        sc=score_prev.loc[pd.Timestamp(udays[di])].reindex(cols).to_numpy(float)
        cond=(G[idx]<=-2.5)
        if market_filter: cond&=(spy[idx]>-0.15)[:,None]
        cond[:3]=False; cond[22:]=False
        first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]+1; pr=On[idx[b],j]
            if np.isfinite(pr) and np.isfinite(sc[j]): ev.append((di,cols[j],pr,On[idx[b:],j]/pr-1,Hn[idx[b:],j]/pr-1,Ln[idx[b:],j]/pr-1,sc[j],b,G[idx[b-1],j]))
    return ev
def result(ev,tp,sl):
    out=[]
    for e in ev:
        o,h,l=e[3],e[4],e[5]
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            if sl is not None and l[k]<=-sl/100: r=min(-sl/100,o[k]) if k>0 else -sl/100; break
            if tp is not None and h[k]>=tp/100: r=max(tp/100,o[k]) if k>0 else tp/100; break
        out.append(r-COST)
    return np.array(out)
for mf in [False,True]:
    ev=signals(mf); sc=np.array([e[6] for e in ev]); days=np.array([e[0] for e in ev]); cr=crash[days]
    Gd={(tp,sl):result(ev,tp,sl) for tp in TP for sl in SL}
    print(f"\n==== market filter {mf}: {len(ev)} drops of 2.5%+ below VWAP; score 70+: {(sc>=70).sum()}, 50-69: {((sc>=50)&(sc<70)).sum()}, under 50: {(sc<50).sum()}")
    for name,m in [('score 70+',sc>=70),('score 50-69',(sc>=50)&(sc<70)),('score under 50',sc<50),('score 70+ before sell-off',(sc>=70)&~cr),('score 70+ during sell-off',(sc>=70)&cr)]:
        if m.sum()<5: print(name,'too few',m.sum()); continue
        t=pd.DataFrame([[Gd[(tp,sl)][m].mean()*100 for sl in SL] for tp in TP],index=[f"+{tp}%" if tp else 'none' for tp in TP],columns=[f"{sl}%" if sl else 'none' for sl in SL]).round(2)
        mx=np.array([e[4].max() for e,mm in zip(ev,m) if mm])
        print(f"\n## {name}: {m.sum()} trades on {len(set(days[m]))} days; ever up 1.5%: {(mx>=.015).mean()*100:.0f}%, 2.5%: {(mx>=.025).mean()*100:.0f}%, 5%: {(mx>=.05).mean()*100:.0f}%"); print(t.to_string())
    if not mf:
        m=sc>=70; x=Gd[(1.5,None)]; y=Gd[(5,2.5)]
        L_=pd.DataFrame([(str(udays[e[0]]),e[1],group[e[1]],int(e[6]),round(e[8],1),round(e[2],2)) for e in ev],columns=['date','symbol','group','score','below_vwap','entry']).assign(tp15_nostop=(x*100).round(2),tp5_sl25=(y*100).round(2))
        L_[m].to_csv('data/cache/market_wide_70_trades.csv',index=False); print(L_[m].to_string()); print(L_[m].groupby('group').size())
