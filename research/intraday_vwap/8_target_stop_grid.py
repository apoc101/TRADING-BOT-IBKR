"""Grid of take-profit and stop-loss levels on the intraday AI-name trades (same entry rule as the account log)."""
import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,S,group=[X[k] for k in 'O H L C stretch group'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,udays,crash=Y['dnum'],Y['udays'],Y['crash']
ai=[s for s in C.columns if group[s]=='AI infrastructure']
On,Hn,Ln,Cn,Sn=[x[ai].to_numpy(float) for x in (O,H,L,C,S)]; spy=S['SPY'].to_numpy()
COST=0.0032; TP=[1,1.5,2,2.5,3,4,5,7.5,None]; SL=[1,1.5,2,2.5,3,4,5,None]
rng=np.random.default_rng(5)
def signals(mode):
    ev=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if not np.isfinite(Sn[idx]).any(): continue
        if mode=='vwap':
            cond=(Sn[idx]<=-0.3)&(spy[idx]>-0.15)[:,None]; cond[:3]=False; cond[22:]=False
            first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        else:
            first=np.where(np.isfinite(Sn[idx[3]]),rng.integers(3,22,size=len(ai)),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]+1; p=On[idx[b],j]
            if np.isfinite(p): ev.append((di,j,p,On[idx[b:],j]/p-1,Hn[idx[b:],j]/p-1,Ln[idx[b:],j]/p-1))
    return ev
def result(ev,tp,sl):
    out=[]
    for di,j,p,o,h,l in ev:
        r=None
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break            # sold at the open of the last bar
            if sl is not None and l[k]<=-sl/100: r=min(-sl/100,o[k]) if k>0 else -sl/100; break
            if tp is not None and h[k]>=tp/100: r=max(tp/100,o[k]) if k>0 else tp/100; break
        out.append(r-COST)
    return np.array(out)
for mode in ['vwap','random']:
    ev=signals(mode); days=np.array([e[0] for e in ev]); half=days<np.median(np.unique(days)); cr=crash[days]
    G={}
    for tp in TP:
        for sl in SL: G[(tp,sl)]=result(ev,tp,sl)
    def tab(mask,title):
        t=pd.DataFrame([[G[(tp,sl)][mask].mean()*100 for sl in SL] for tp in TP],index=[f"target {tp}%" if tp else 'no target' for tp in TP],columns=[f"stop {sl}%" if sl else 'no stop' for sl in SL]).round(2)
        print(f"\n## {mode}: {title} ({mask.sum()} trades), average net % per trade"); print(t.to_string()); return t
    allm=np.ones(len(ev),bool); t=tab(allm,'all days'); t1=tab(half,'first half'); t2=tab(~half,'second half'); tab(~cr,'before sell-off'); tab(cr,'during sell-off')
    best=max(G,key=lambda k:G[k].mean()); b1=max(G,key=lambda k:G[k][half].mean()); b2=max(G,key=lambda k:G[k][~half].mean())
    print('best overall',best,round(G[best].mean()*100,2),'| best in first half',b1,'first %.2f second %.2f'%(G[b1][half].mean()*100,G[b1][~half].mean()*100),'| best in second half',b2,'second %.2f first %.2f'%(G[b2][~half].mean()*100,G[b2][half].mean()*100))
    print('rank correlation of the grid between halves: %.2f'%pd.Series(t1.values.ravel()).rank().corr(pd.Series(t2.values.ravel()).rank()))
    x=G[(5,2.5)]; print('+5/-2.5: avg %.2f%% win %.0f%%'%(x.mean()*100,(x>0).mean()*100), 'cells above zero:',int((t.values>0).sum()),'of',t.size)
    for k in [(5,2.5),(2.5,2.5),best]:
        e=[(h.max()>=k[0]/100 if k[0] else False) for *_,h,l in ev]; print(k,'reach target at any point (ignoring stop) %.0f%%'%(np.mean(e)*100))
