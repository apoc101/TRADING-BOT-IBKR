"""Run each AXIOM strategy as a bot would: one £1,000 account, £400 trades, at most 2 open at once,
signals taken in time order across all stocks (ties: most traded stock first), IBKR tiered fees."""
import pandas as pd, numpy as np, glob, sys
MODE=sys.argv[1] if len(sys.argv)>1 else 'recent'
GBPUSD=1.30; START=1000.0; SIZE=400.0; SLOTS=2
def comm_pct(size_gbp):  # IBKR tiered: ~$0.35 min commission + ~$0.02 exchange/clearing/regulatory per order, both sides
    return 2*0.37/(size_gbp*GBPUSD)*100
def load():
    t=pd.concat([pd.read_pickle(f) for f in glob.glob(f'trades_{MODE}/*.pkl')],ignore_index=True)
    t=t[(t.symbol!='TJX')]
    return t
def bot(s, long_only, size=SIZE, slots=SLOTS):
    if long_only: s=s[s.dir==1]
    s=s.sort_values(['date','entry_bar','adv'],ascending=[True,True,False])
    eq=START; taken=[]; open_=[]; cur=None
    for r in s.itertuples():
        if r.date!=cur: cur=r.date; open_=[]
        open_=[x for x in open_ if x>=r.entry_bar]   # positions still open at this bar
        if len(open_)>=slots: continue
        open_.append(r.exit_bar); taken.append(r.Index)
    k=s.loc[taken].copy()
    eq=START; sz=[]; g=[]; net=[]
    for r in k.itertuples():          # trade size shrinks if the account falls below £400; bot stops under £100
        z=min(size,eq)
        if z<100: break
        n=r.slip_pct-comm_pct(z); sz.append(z); net.append(n); g.append(z*n/100); eq+=z*n/100
    ran_out=str(k.date.iloc[len(g)]) if len(g)<len(k) else ''
    k=k.iloc[:len(g)].copy(); k.attrs['ran_out']=ran_out; k['size']=sz; k['net_pct']=net; k['gbp']=g; k['equity']=START+np.cumsum(g)
    return k
def stats(k, years):
    if k.empty: return {}
    eq=np.r_[START,k.equity.values]; dd=((np.maximum.accumulate(eq)-eq)/np.maximum.accumulate(eq)).max()*100
    return dict(trades=len(k),account_ran_out=k.attrs.get('ran_out',''),per_year=len(k)/years,win=(k.net_pct>0).mean()*100,before_pct=k.gross_pct.mean(),
        after_pct=k.net_pct.mean(),end_gbp=eq[-1],gbp_per_year=(eq[-1]-START)/years,max_dd_pct=dd)
if __name__=='__main__':
    t=load(); t=t[(t.prev_close>=5)&(t.adv>=10e6)]
    years=2.0 if MODE=='recent' else (pd.Timestamp('2026-11-24')-pd.Timestamp('2016-01-04')).days/365.25
    rows=[]
    for name,s in t.groupby('strategy'):
        for lo in (True,False):
            k=bot(s,lo); rows.append(dict(strategy=name,mode='long only' if lo else 'long+short',**stats(k,years)))
    pd.set_option('display.width',250); pd.set_option('display.precision',3)
    print(pd.DataFrame(rows).to_string())
