"""Intraday trades with a fixed +2.5% take-profit: VWAP-drop entries against random entry times."""
import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,adr_b,S,group,day,bar=[X[k] for k in 'O H L C vwap adr_b stretch group day bar'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,crash,G,udays=Y['dnum'],Y['crash'],Y['G'],Y['udays']
syms=np.array(C.columns); On,Hn,Ln,Cn,An,Sn=[x.to_numpy(float) for x in (O,H,L,C,adr_b,S)]
COST=0.0032; rng=np.random.default_rng(3)
def run(entry, tp, sl):
    rows=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if len(idx)<26: continue
        s=Sn[idx]
        if entry=='random':
            first=rng.integers(2,22,size=s.shape[1]); first=np.where(np.isfinite(An[idx[0]]),first,-1)
        else:
            cond=(s<=-entry); cond[:2]=False; cond[22:]=False
            first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]; e=idx[b+1]; p=On[e,j]
            if not np.isfinite(p) or not np.isfinite(An[idx[b],j]): continue
            target=p*(1+tp); stop=p*(1-sl) if sl else -np.inf
            px=None; why='close'
            for t in idx[b+1:]:
                if Ln[t,j]<=stop: px=stop if t==e else min(stop,On[t,j]); why='stop'; break
                if Hn[t,j]>=target: px=target; why='target'; break
            if px is None: px=Cn[idx[-1],j]
            rows.append((di,j,px/p-1-COST,why,str(udays[di]),b,p,px))
    return pd.DataFrame(rows,columns=['day','j','ret','why','date','bar','entry','exit'])
out=[]; keep={}
for label,(entry,tp,sl) in {'Buy 0.3 below VWAP, +2.5% target, -2.5% stop':(0.3,0.025,0.025),'Random time, +2.5% target, -2.5% stop':('random',0.025,0.025),
                            'Buy 0.3 below VWAP, +2.5% target, no stop':(0.3,0.025,None),'Random time, +2.5% target, no stop':('random',0.025,None),
                            'Buy 0.5 below VWAP, +2.5% target, -2.5% stop':(0.5,0.025,0.025)}.items():
    tr=run(entry,tp,sl); keep[label]=tr
    for gname in ['AI infrastructure','Other tech (S&P IT)','Non-AI, most volatile fifth','Non-AI, the rest']:
        t=tr[G[gname][tr.j.values]]
        for reg,m in [('all days',np.ones(len(t),bool)),('before sell-off',~crash[t.day.values]),('during sell-off',crash[t.day.values])]:
            x=t[m]
            out.append({'trade':label,'group':gname,'days':reg,'trades':len(x),'target_hit_%':(x.why=='target').mean()*100,'stopped_%':(x.why=='stop').mean()*100,
                        'avg_win_%':x.ret[x.ret>0].mean()*100,'avg_loss_%':x.ret[x.ret<=0].mean()*100,'win_%':(x.ret>0).mean()*100,'avg_net_%':x.ret.mean()*100})
df=pd.DataFrame(out).round(2); print(df.to_string(index=False))
t=keep['Buy 0.3 below VWAP, +2.5% target, -2.5% stop']; t['symbol']=syms[t.j.values]; t=t[G['AI infrastructure'][t.j.values]]
t.to_csv('data/cache/intraday_tp_trades.csv',index=False)
