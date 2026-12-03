import pickle,numpy as np,pandas as pd,sys
from sim import *
from run import ev,summ
pd.set_option('display.width',250); pd.set_option('display.max_rows',300)
res=[]; allt={}
for entry in ['spike','stall','stall_red']:
  for N in ([0] if entry=='spike' else [1,2,3,5]):
    for sm in ['peak','pct']:
      for hold,tgt in [(3,None),(5,None),(10,None),(20,None),(10,0.2),(20,0.3),(20,0.5)]:
        rows=[trade(s,t,b,r,entry=entry,N=N,stop_mode=sm,stop_pct=0.3,hold=hold,tgt=tgt) for s,t,b,r in ev]
        df=pd.DataFrame([x for x in rows if x]); lab=f'{entry}|N{N}|{sm}|h{hold}|t{tgt}'
        allt[lab]=df
        for bk,m in [('all',df.px>0),('px>=5',df.px>=5),('px1-5',(df.px>=1)&(df.px<5)),('px<1',df.px<1)]:
            o=summ(df[m],lab); o['bucket']=bk; res.append(o)
R=pd.DataFrame(res); R.to_csv('grid2.csv',index=False)
pickle.dump(allt,open('allt.pkl','wb'))
cols=['var','bucket','n','design_n','design_gross','design_net','test_n','test_gross','test_net','win%','worst','stop%']
print(R[R.bucket.isin(['all','px>=5'])][cols].round(2).to_string())
