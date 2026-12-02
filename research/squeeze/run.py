import pickle,numpy as np,pandas as pd,sys,random
from sim import *
ev=pickle.load(open('events_1.0.pkl','rb'))
def runset(**kw):
    rows=[trade(s,t,b,r,**kw) for s,t,b,r in ev]
    return pd.DataFrame([x for x in rows if x])
def summ(df,lab):
    if len(df)==0: return dict(var=lab,n=0)
    out=dict(var=lab,n=len(df))
    for nm,m in [('all',slice(None)),('design',df.entry<'2022'),('test',df.entry>='2022')]:
        x=df[m] if nm!='all' else df
        out[f'{nm}_n']=len(x); out[f'{nm}_gross']=x.raw_ret.mean()*100; out[f'{nm}_net']=x.net.mean()*100
    out['win%']=(df.net>0).mean()*100; out['med']=df.net.median()*100; out['worst']=df.net.min()*100
    out['stop%']=df.reason.str.contains('stop').mean()*100
    return out
if __name__=='__main__':
    res=[]
    for entry in ['spike','stall','stall_red']:
      for N in ([0] if entry=='spike' else [1,2,3,5]):
        for sm in ['peak','pct30']:
          for hold,tgt in [(5,None),(10,None),(20,None),(20,0.3),(10,0.2)]:
            df=runset(entry=entry,N=N,stop_mode='peak' if sm=='peak' else 'pct',stop_pct=0.3,hold=hold,tgt=tgt)
            res.append(summ(df,f'{entry} N{N} {sm} h{hold} t{tgt}'))
    R=pd.DataFrame(res); pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
    print(R.round(2).to_string())
    R.to_csv('grid.csv',index=False)
