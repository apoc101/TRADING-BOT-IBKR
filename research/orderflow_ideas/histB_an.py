import pandas as pd, numpy as np
R=pd.read_pickle('/tmp/of/work/histB.pkl')
R=R.sort_values('te').groupby(['date','symbol','H'],as_index=False).first()
R['grp']=pd.cut(R.rel15,[-9,-0.01,0.01,9],labels=['laggard(<-1%)','with market','leader(>+1%)'])
R['half']=np.where(R.date<20260901,'May-Aug','Sep-Nov')
def st(x):
    dm=x.groupby('date').net.mean()
    return pd.Series(dict(n=len(x),days=len(dm),gross=x.gross.mean()*100,net=x.net.mean()*100,day_t=dm.mean()/dm.std()*np.sqrt(len(dm)),days_pos=(dm>0).mean()))
out=R.groupby(['H','grp','half'],observed=True).apply(st).round(2)
print(out.to_string())
print(R.groupby(['H','grp'],observed=True).apply(st).round(2).to_string())
print('median cost round trip %', ((R.spr/1e4)+2*__import__('sim').fee(R.px)).median()*100 if False else '')
