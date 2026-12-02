import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',300)
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,adr_b,S,group,day,bar=[X[k] for k in 'O H L C vwap adr_b stretch group day bar'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,crash,G,udays=Y['dnum'],Y['crash'],Y['G'],Y['udays']
syms=np.array(C.columns); B=bar.values; T,N=C.shape
On,Hn,Ln,Cn,Vw,An,Sn=[x.to_numpy(float) for x in (O,H,L,C,vwap,adr_b,S)]
spy=Sn[:,list(syms).index('SPY')]
COST=0.0032
def run(kind,thr,stop_k=0.3,confirm=False,own_move=False):
    """one trade per stock per day. kind: 'fade' buys a drop below VWAP, 'follow' buys a rise above it."""
    rows=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if len(idx)<26 or not np.isfinite(An[idx[0]]).any(): continue
        s=Sn[idx]; 
        cond=(s<=-thr) if kind=='fade' else (s>=thr)
        cond[:2]=False; cond[22:]=False
        if confirm:
            green=Cn[idx]>On[idx]
            cond&= green if kind=='fade' else green
        if own_move: cond&=(np.abs(spy[idx])<0.15)[:,None]
        first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]; e=idx[b+1]; entry=On[e,j]; a=An[idx[b],j]
            if not np.isfinite(entry) or not np.isfinite(a): continue
            v=Vw[idx[b],j]
            if kind=='fade': target=v; stop=entry*(1-stop_k*a)
            else: target=np.inf; stop=min(v, entry*(1-0.0005))
            if (kind=='fade' and entry>=target) or entry<=stop: continue
            px=None; why='close'
            for t in idx[b+1:]:
                if Ln[t,j]<=stop: px=min(stop,On[t,j]) if t!=e else stop; why='stop'; break
                if Hn[t,j]>=target: px=target; why='target'; break
            if px is None: px=Cn[idx[-1],j]
            rows.append((di,j,px/entry-1-COST,why,s[b,j],b))
    return pd.DataFrame(rows,columns=['day','j','ret','why','stretch','bar'])
def summ(tr,label):
    out=[]
    for gname,gm in G.items():
        t=tr[gm[tr.j.values]]
        for reg,m in [('all',np.ones(len(t),bool)),('sell-off',crash[t.day.values]),('before',~crash[t.day.values])]:
            x=t[m]
            if len(x)<30: out.append((gname,reg,len(x),np.nan,np.nan,np.nan,np.nan,np.nan)); continue
            dm=x.groupby('day').ret.mean()
            out.append((gname,reg,len(x),x.ret.mean()*100,(x.ret>0).mean()*100,x.ret[x.ret>0].sum()/-x.ret[x.ret<=0].sum(),dm.mean()*100,dm.mean()/dm.std()*np.sqrt(len(dm))))
    df=pd.DataFrame(out,columns=['group','days','trades','avg_net_%','win_%','PF','avg_of_daily_avgs_%','t']).round(2)
    print('\n##',label); print(df.pivot(index='group',columns='days',values=['trades','avg_net_%','PF','avg_of_daily_avgs_%','t']).reindex(G.keys()).to_string())
    return df
res={}
for label,kw in {
 'FADE: buy 0.3 daily ranges below VWAP, sell at VWAP, stop 0.3 lower':dict(kind='fade',thr=0.3),
 'FADE: buy 0.5 below VWAP':dict(kind='fade',thr=0.5),
 'FADE 0.3 with a green bar first':dict(kind='fade',thr=0.3,confirm=True),
 'FADE 0.3 only when the market itself is calm':dict(kind='fade',thr=0.3,own_move=True),
 'FADE 0.3, wide stop (0.6)':dict(kind='fade',thr=0.3,stop_k=0.6),
 'FOLLOW: buy 0.3 above VWAP, hold to close, stop at VWAP':dict(kind='follow',thr=0.3),
 'FOLLOW 0.3 only when the market itself is calm':dict(kind='follow',thr=0.3,own_move=True),
}.items():
    tr=run(**kw); res[label]=(tr,summ(tr,label)); print(tr.why.value_counts(normalize=True).round(2).to_dict(), 'gross avg %.2f%%'%((tr.ret.mean()+COST)*100))
pickle.dump(res,open('data/cache/intra3.pkl','wb'))
