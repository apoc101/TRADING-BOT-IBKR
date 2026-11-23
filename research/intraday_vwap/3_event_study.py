import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,adr_b,S,group,day,bar,peak,trough=[X[k] for k in 'O H L C vwap adr_b stretch group day bar peak trough'.split()]
syms=np.array(C.columns); Dv=np.array(day.values); B=bar.values; T=len(C)
On,Hn,Ln,Cn,Vw,An,Sn=[x.to_numpy(float) for x in (O,H,L,C,vwap,adr_b,S)]
udays=sorted(set(Dv)); didx={d:i for i,d in enumerate(udays)}; dnum=np.array([didx[d] for d in Dv])
last_of_day=np.array([np.where(dnum==i)[0][-1] for i in range(len(udays))])[dnum]   # index of the last bar of each bar's day
close_px=Cn[last_of_day]                                                             # session close per bar
crash=(pd.Series(udays)>peak).values & (pd.Series(udays)<=trough).values; crash_b=crash[dnum]
grp=group.reindex(syms).values
G={'AI infrastructure':grp=='AI infrastructure'}
adr_last=X['adr'].iloc[-1].reindex(syms).values
nonai=(grp!='AI infrastructure')&(grp!='ETF')
G['Other tech (S&P IT)']=grp=='Information Technology'
G['Non-AI, most volatile fifth']=nonai&(adr_last>=np.nanquantile(adr_last[nonai],0.8))
G['Non-AI, the rest']=nonai&~G['Non-AI, most volatile fifth']
for s in ['Financials','Health Care','Energy','Consumer Discretionary','Industrials','Utilities']: G[s]=grp==s
# ---------- 1. event study: stretch at bar t (10:00-15:00), forward return from next bar open
valid_t=(B>=2)&(B<=21)
nxt=np.vstack([On[1:],np.full((1,On.shape[1]),np.nan)])
def fwd(k):   # close k bars after entry bar, same day only
    out=np.full_like(Cn,np.nan); idx=np.arange(T)+k; ok=(idx<T)
    ok[ok]&=(dnum[idx[ok]]==dnum[np.where(ok)[0]])
    out[ok]=Cn[idx[ok]]; return out/nxt-1
f1h=fwd(4); fcl=close_px[:, :]/nxt-1
edges=[-9,-1,-0.6,-0.3,0.3,0.6,1,9]; labels=['crash: over 1.0 below','0.6 to 1.0 below','0.3 to 0.6 below','near VWAP','0.3 to 0.6 above','0.6 to 1.0 above','pump: over 1.0 above']
def table(mask_days,title):
    rows=[]
    for gname,gm in G.items():
        row={'group':gname}
        for lo,hi,lab in zip(edges[:-1],edges[1:],labels):
            m=(Sn>lo)&(Sn<=hi)&valid_t[:,None]&gm[None,:]&mask_days[:,None]&np.isfinite(fcl)
            # day-clustered mean: average of per-day means
            dm=pd.Series(np.where(m,fcl,np.nan).ravel()).groupby(np.repeat(dnum,len(syms))).mean().dropna()
            row[lab]=f"{np.nanmean(fcl[m])*100:+.2f}% ({m.sum()//1000}k, t={dm.mean()/dm.std()*np.sqrt(len(dm)):+.1f})" if m.sum()>200 else '-'
        rows.append(row)
    print('\n##',title); print(pd.DataFrame(rows).set_index('group').to_string())
alld=np.ones(T,bool)
table(alld,'Return from the next bar to the close, by how stretched the price is from VWAP (in daily ranges). All days')
table(crash_b,'Same, AI sell-off days only'); table(~crash_b,'Same, days outside the sell-off')
pickle.dump(dict(dnum=dnum,last_of_day=last_of_day,crash=crash,G=G,udays=udays),open('data/cache/intra2.pkl','wb'))
