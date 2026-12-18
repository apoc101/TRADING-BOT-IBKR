import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
import pandas as pd, numpy as np, json
from sim import trades, summ
g=pd.read_pickle('/tmp/of/work/feat.pkl')
base=(~g.is_etf)&(g.mid>=1)&(g.spread_bps<=200)&(g.tod>=575)
bands={'tight<30':g.spread_bps<30,'mid30-100':(g.spread_bps>=30)&(g.spread_bps<100),'wide100-200':(g.spread_bps>=100)}
I={}
# A absorption dip-buy
for X in (0.015,0.03):
    dip=g.ret_15<=-X
    I[f'A_absorb_dip{int(X*1000)/10}']=(dip&(g.imb5>=0.25)&(g.l1_imb>0), dip)   # (signal, control)
# B leaders hold during market flush
fl=g.spy_ret_15<=-0.0025
I['B_leader_in_flush']=(fl&(g.rel_15>=0.01)&(g.imb5>0), fl)
# D capitulation then flip (hot names with tape)
cap=(g.ret_15<=-0.03)&(g.speedrel>=2)
I['D_capitulation_flip']=(cap&(g.ret>0)&(g.l1_imb>0.2), cap)
# E spread back to normal after widening, book bid-lean
wid=g.sprrel_l5>=1.8
I['E_spread_normalised']=(wid&(g.sprrel<=1.1)&(g.imb5>0), wid)
rows=[]; ntr=0; keep={}
for name,(sig,ctl) in I.items():
    for H in (15,30,60):
        for bn,bm in bands.items():
            for kind,s in (('signal',sig),('control',ctl)):
                tr=trades(g,(s&base&bm).fillna(False),H)
                r=summ(tr,name); r.update(H=H,band=bn,kind=kind); rows.append(r)
                if kind=='signal': ntr+=1; keep[(name,H,bn)]=tr
R=pd.DataFrame(rows)
pd.set_option('display.width',250)
print(R[['idea','H','band','kind','all_n','all_gross','all_net','all_t','all_days_pos','des_net','des_n','chk_net','chk_n']].round(2).to_string())
print('signal trials',ntr)
R.to_csv('/tmp/of/work/batch1.csv',index=False)
pd.to_pickle(keep,'/tmp/of/work/batch1_trades.pkl')
