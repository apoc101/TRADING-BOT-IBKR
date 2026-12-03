import pickle,numpy as np,pandas as pd
from sim import *
from run import ev
pd.set_option('display.width',250)
ev2=[e for e in ev if e[3]>=2.0]
print(len(ev2))
res=[]
def st(x): return x.mean()*100, x.mean()/x.std()*np.sqrt(len(x)) if len(x)>2 else np.nan
for entry,N in [('spike',0),('stall',1),('stall',2),('stall',3),('stall_red',2)]:
  for sm in ['peak','pct']:
    for hold,tgt in [(3,None),(5,None),(10,None),(10,0.2),(20,0.3),(20,0.5)]:
      for bm in ['base','high']:
        rows=[trade(s,t,b,r,entry=entry,N=N,stop_mode=sm,stop_pct=0.3,hold=hold,tgt=tgt,bmode=bm) for s,t,b,r in ev2]
        df=pd.DataFrame([x for x in rows if x])
        o=dict(var=f'{entry}|N{N}|{sm}|h{hold}|t{tgt}',borrow=bm,n=len(df))
        for per,m in [('des',df.entry<'2022'),('test',df.entry>='2022')]:
            y=df[m]; o[per+'_n']=len(y); o[per+'_gross']=y.raw_ret.mean()*100; o[per+'_net'],o[per+'_t']=st(y.net)
        o['px>=3_test_net']=df[(df.entry>='2022')&(df.px>=3)].net.mean()*100
        o['worst']=df.net.min()*100
        res.append(o)
R=pd.DataFrame(res); R.to_csv('run2x.csv',index=False)
print(R[R.borrow=='base'].sort_values('des_net',ascending=False).round(2).to_string())
print(R[R.borrow=='high'].sort_values('des_net',ascending=False).head(6).round(2).to_string())
