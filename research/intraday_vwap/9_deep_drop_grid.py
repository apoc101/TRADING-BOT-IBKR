"""Target and stop grid for AI-name trades bought only when the price is at least 2.5% below the session VWAP."""
import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,S,group=[X[k] for k in 'O H L C vwap stretch group'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,udays,crash=Y['dnum'],Y['udays'],Y['crash']
COST=0.0032; TP=[1,1.5,2,2.5,3,4,5,7.5,None]; SL=[1,1.5,2,2.5,3,4,5,None]
spy=S['SPY'].to_numpy(); warm=np.isfinite(S['SPY'].to_numpy())
def signals(cols,drop,market_filter):
    On,Hn,Ln,Cn=[x[cols].to_numpy(float) for x in (O,H,L,C)]; G=(C[cols]/vwap[cols]-1).to_numpy(float)*100; ev=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if not warm[idx].any(): continue
        cond=(G[idx]<=-drop)
        if market_filter: cond&=(spy[idx]>-0.15)[:,None]
        cond[:3]=False; cond[22:]=False
        first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]+1; p=On[idx[b],j]
            if np.isfinite(p): ev.append((di,cols[j],p,On[idx[b:],j]/p-1,Hn[idx[b:],j]/p-1,Ln[idx[b:],j]/p-1,G[idx[b-1],j],b))
    return ev
def result(ev,tp,sl):
    out=[]
    for di,j,p,o,h,l,g,b in ev:
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            if sl is not None and l[k]<=-sl/100: r=min(-sl/100,o[k]) if k>0 else -sl/100; break
            if tp is not None and h[k]>=tp/100: r=max(tp/100,o[k]) if k>0 else tp/100; break
        out.append(r-COST)
    return np.array(out)
ai=[s for s in C.columns if group[s]=='AI infrastructure']; other=[s for s in C.columns if group[s] not in ('AI infrastructure','ETF')]
for label,cols,mf in [('AI names, market not falling',ai,True),('AI names, any market',ai,False),('All other stocks, any market',other,False)]:
    ev=signals(cols,2.5,mf); days=np.array([e[0] for e in ev]); cr=crash[days]; half=days<np.median(np.unique(days))
    G={(tp,sl):result(ev,tp,sl) for tp in TP for sl in SL}
    def tab(mask,title):
        t=pd.DataFrame([[G[(tp,sl)][mask].mean()*100 for sl in SL] for tp in TP],index=[f"+{tp}%" if tp else 'none' for tp in TP],columns=[f"{sl}%" if sl else 'none' for sl in SL]).round(2)
        print(f"\n## {label}: {title} ({mask.sum()} trades on {len(set(days[mask]))} days)"); print(t.to_string()); return t
    t=tab(np.ones(len(ev),bool),'all days'); tab(~cr,'before sell-off'); tab(cr,'during sell-off')
    best=max(G,key=lambda k:G[k].mean()); b1=max(G,key=lambda k:G[k][half].mean())
    x=G[best]; dm=pd.Series(x).groupby(days).mean()
    print('best',best,'avg %.2f%% win %.0f%% | day-level t=%.1f | best of first half'%(x.mean()*100,(x>0).mean()*100,dm.mean()/dm.std()*np.sqrt(len(dm))),b1,'first %.2f second %.2f'%(G[b1][half].mean()*100,G[b1][~half].mean()*100),'| cells >0:',int((t.values>0).sum()))
    mx=np.array([e[4].max() for e in ev]); print('ever up 1.5%%: %.0f%%, 2.5%%: %.0f%%, 5%%: %.0f%%; median drop at entry %.1f%%'%((mx>=.015).mean()*100,(mx>=.025).mean()*100,(mx>=.05).mean()*100,np.median([e[6] for e in ev])))
    if label.startswith('AI names, any'):
        pd.DataFrame([(str(udays[e[0]]),e[1],e[7],e[2],e[6]) for e in ev],columns=['date','symbol','bar','entry','gap']).assign(r_5_25=G[(5,2.5)]*100,r_best=G[best]*100).to_csv('data/cache/deep_drop_trades.csv',index=False)
        s=pd.Series(G[(None,None)],index=[e[1] for e in ev]); print(s.groupby(level=0).agg(['size','mean']).sort_values('size').tail(12).round(4).to_string())
