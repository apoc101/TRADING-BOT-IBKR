import pickle,numpy as np,pandas as pd,math
from sim import *
from run import ev
from bench import build_index,random_match
pd.set_option('display.width',250)
ev2=[e for e in ev if e[3]>=2.0]
V={'S1 spike, 30% stop, 5d':dict(entry='spike',N=0,stop_mode='pct',hold=5,tgt=None),
   'S2 stall 3d, stop above peak, 10d':dict(entry='stall',N=3,stop_mode='peak',hold=10,tgt=None),
   'S3 stall 2d, stop above peak, 5d':dict(entry='stall',N=2,stop_mode='peak',hold=5,tgt=None)}
idx=build_index()
iwm_d,iwm_a=D['IWM']; iwm=pd.Series(iwm_a[:,3],index=pd.to_datetime(iwm_d))
def N(x): return 0.5*(1+math.erf(x/math.sqrt(2)))
def bsput(S,K,T,s):
    if T<=0: return max(K-S,0)
    d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); d2=d1-s*math.sqrt(T)
    return K*N(-d2)-S*N(-d1)
summ=[];T={}
for name,kw in V.items():
    rows=[trade(s,t,b,r,stop_pct=0.3,**kw) for s,t,b,r in ev2]
    df=pd.DataFrame([x for x in rows if x]); T[name]=df
    rb=random_match(df,idx,reps=5,hold=kw['hold'],tgt=None)
    # inverse IWM over same window
    inv=[]
    for _,r in df.iterrows():
        a=iwm.asof(pd.Timestamp(r.entry)-pd.Timedelta(days=1)); b=iwm.asof(pd.Timestamp(r.exit)); inv.append(-(b/a-1))
    df['inv_iwm']=inv
    # puts: 30-day ATM put, entry IV x, exit IV 0.8x, 10% round-trip premium spread
    for iv in [1.5,2.5]:
        pr=[]
        for _,r in df.iterrows():
            p0=bsput(r.ep,r.ep,30/365,iv); p1=bsput(r.exitpx,r.ep,(30-r.days)/365,iv*0.8)
            pr.append((p1*0.95-p0*1.05)/(p0*1.05))
        df[f'put_iv{int(iv*100)}']=pr
    for per,m,mr in [('design',df.entry<'2022',rb.entry<'2022'),('test',df.entry>='2022',rb.entry>='2022')]:
        y=df[m]
        summ.append(dict(strategy=name,period=per,n=len(y),per_year=len(y)/(6 if per=='design' else 4.9),gross=y.raw_ret.mean()*100,random_gross=rb[mr].raw_ret.mean()*100,
            borrow=y.borrow.mean()*100,slip_comm=(y.raw_ret-y.net-y.borrow).mean()*100,net=y.net.mean()*100,
            net_t=y.net.mean()/y.net.std()*np.sqrt(len(y)),win=(y.net>0).mean()*100,worst=y.net.min()*100,
            share_px_lt3=(y.px<3).mean()*100,net_px_ge3=y[y.px>=3].net.mean()*100,inv_iwm=y.inv_iwm.mean()*100,
            put150=y.put_iv150.mean()*100,put250=y.put_iv250.mean()*100))
S=pd.DataFrame(summ); print(S.round(2).to_string()); S.to_csv('final_summary.csv',index=False)
pickle.dump(T,open('final_trades.pkl','wb'))
