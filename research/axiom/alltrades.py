import pandas as pd, numpy as np, sys
from sim import load, comm_pct
t=load(); t=t[(t.prev_close>=5)&(t.adv>=10e6)]
pd.set_option('display.width',250); pd.set_option('display.precision',3)
def tab(s):
    a=s.slip_pct-comm_pct(400)
    return pd.Series(dict(trades=len(s),stocks=s.symbol.nunique(),win=(a>0).mean()*100,before=s.gross_pct.mean(),after_slip=s.slip_pct.mean(),
        after_400=a.mean(),after_300=(s.slip_pct-comm_pct(300)).mean(),t_before=s.gross_pct.mean()/s.gross_pct.std()*np.sqrt(len(s)),
        long_before=s[s.dir==1].gross_pct.mean(),short_before=s[s.dir==-1].gross_pct.mean(),risk_pct=(s.risk/s.entry*100).mean()))
print(t.groupby('strategy').apply(tab).sort_values('before',ascending=False).to_string())
t['year']=pd.to_datetime(t.date).dt.year
print(t.pivot_table(index='strategy',columns='year',values='gross_pct',aggfunc='mean').round(3).to_string())
