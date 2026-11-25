import pandas as pd, datetime as dt
from engine import *
df=pd.read_pickle('qqq_rth.pkl')
w=df[(df.date>=dt.date(2024,11,25))&(df.date<=dt.date(2026,11,24))]
t,n=run(w); t.to_csv('trades_2y.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.precision',2)
print(n); print(summarise(t,n).to_string())
