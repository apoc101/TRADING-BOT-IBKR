import pickle,numpy as np,pandas as pd,math,json
from sim import *
from run import ev
from acct import sim
from bench import build_index,random_match
ev2=[e for e in ev if e[3]>=2.0]
idx=build_index()
iwm_d,iwm_a=D['IWM']; iwm=pd.Series(iwm_a[:,3],index=pd.to_datetime(iwm_d))
def Nf(x): return 0.5*(1+math.erf(x/math.sqrt(2)))
def bsput(S,K,T,s):
    if T<=0: return max(K-S,0)
    d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); d2=d1-s*math.sqrt(T); return K*Nf(-d2)-S*Nf(-d1)
RULES={'n3h10':dict(entry='stall',N=3,stop_mode='peak',cap=0.5,hold=10,tgt=None),'n2h10':dict(entry='stall',N=2,stop_mode='peak',cap=0.5,hold=10,tgt=None),'n2h5':dict(entry='stall',N=2,stop_mode='peak',cap=0.5,hold=5,tgt=None),'n3h5':dict(entry='stall',N=3,stop_mode='peak',cap=0.5,hold=5,tgt=None)}
res={}
for name,kw in RULES.items():
  for flt in ['px>=3']:
    for bm in ['base','high','low']:
        df=pd.DataFrame([x for x in (trade(s,t,b,r,bmode=bm,**kw) for s,t,b,r in ev2) if x])
        if flt=='px>=3': df=df[df.px>=3]
        key=f'{name}|{flt}|{bm}'
        rows={}
        for per,m,y0,y1,yrs in [('design',df.entry<'2022','2016','2022',6),('test',df.entry>='2022','2022','2027',4.9),('all',df.entry>='2016','2016','2027',10.9)]:
            y=df[m]; eq,n,mdd,cur=sim(df,2500,size_frac=0.1,since=y0,until=y1)
            rows[per]=dict(n=len(y),per_year=round(len(y)/yrs,1),gross=round(y.raw_ret.mean()*100,2),net=round(y.net.mean()*100,2),
                med=round(y.net.median()*100,2),t=round(y.net.mean()/y.net.std()*np.sqrt(len(y)),2),win=round((y.net>0).mean()*100,1),
                worst=round(y.net.min()*100,1),borrow=round(y.borrow.mean()*100,2),costs=round((y.raw_ret-y.net).mean()*100,2),
                acct_end=round(eq),cagr=round(((eq/2500)**(1/yrs)-1)*100,1),maxdd=round(mdd*100,1),taken=n)
            if per=='all' and bm=='base' and flt=='px>=3': rows['curve']=[(c[0],round(c[1])) for c in cur]
        if bm=='base' and flt=='px>=3':
            rb=random_match(df,idx,reps=5,hold=kw['hold'],tgt=None)
            for per,m in [('design',rb.entry<'2022'),('test',rb.entry>='2022')]:
                rows[per]['random_gross']=round(rb[m].raw_ret.mean()*100,2)
            inv=[];p150=[];p250=[]
            for _,r in df.iterrows():
                a=iwm.asof(pd.Timestamp(r.entry)-pd.Timedelta(days=1)); b=iwm.asof(pd.Timestamp(r.exit)); inv.append(-(b/a-1)*100)
                for iv,L in [(1.5,p150),(2.5,p250)]:
                    p0=bsput(r.ep,r.ep,30/365,iv)*1.05; p1=bsput(r.exitpx,r.ep,max(0,30-r.days)/365,iv*0.8)*0.95; L.append((p1-p0)/p0*100)
            rows['inv_iwm']=round(np.mean(inv),2); rows['put150']=round(np.mean(p150),1); rows['put250']=round(np.mean(p250),1)
            df['yr']=df.entry.str[:4]; rows['by_year']=df.groupby('yr').net.agg(['count','mean']).assign(mean=lambda x:(x['mean']*100).round(2)).reset_index().values.tolist()
            df.to_csv(f'trades_cmp_{name}.csv',index=False)
        res[key]=rows
        print(key,{k:v for k,v in rows.items() if k in('design','test')})
json.dump(res,open('n2n3.json','w'),default=str)
