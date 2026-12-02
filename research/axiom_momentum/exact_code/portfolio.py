"""Five $10k portfolios as the AXIOM README describes (news removed, so 4/5/6 of 6 become 3/4/5 of 5)."""
import numpy as np, pandas as pd, math, sys
HS=0.025/100; SLIP=0.01; COMM=0.0035; MINC=0.35
PORTS={'A':(3,1),'B':(4,1),'C':(5,1),'D':(3,0),'E':(3,2)}
def comm(sh): return max(MINC,COMM*sh)
def run(df,k,m,start=10000.0,shorts=True,pilot=False):
    s=df[(df.k==k)]
    if not shorts: s=s[s.side==1]
    s=s.sort_values(['date','bar','score','rv'],ascending=[True,True,False,False])
    eq=start; peak=start; mdd=0; trades=[]
    for date,g in s.groupby('date',sort=True):
        day0=eq; lost=0.0; opn=[]
        def close_until(b):
            nonlocal eq,lost,opn
            keep=[]
            for p in opn:
                if p['xbar']<=b: eq+=p['pnl']; lost+=min(0,p['pnl']); trades.append(p)
                else: keep.append(p)
            opn=keep
        for r in g.itertuples():
            close_until(r.bar)
            if len(opn)>=3: continue
            entry=r.entry*(1+r.side*HS); R=r.R+entry*HS   # stop distance including the spread paid on entry
            cps=0.03 if pilot else 2*SLIP+2*COMM
            budget=(150 if pilot else 0.015*day0)+lost-sum(p['risk'] for p in opn)
            risk=min(0.005*eq,budget)
            if risk<=0: continue
            sh=math.floor((risk-(3 if pilot else 0))/(R+cps))
            if pilot: sh=min(sh,100)
            sh=min(sh,math.floor(max(0,eq-sum(p['notional'] for p in opn))/entry),math.floor(0.01*r.vol))
            if sh<1: continue
            legs=getattr(r,f'legs{m}')
            cost=(3+0.03*sh) if pilot else sh*2*SLIP+comm(sh)+comm(sh/legs)*legs
            if (2*r.R*sh-cost)/(R*sh+cost)<1.5: continue
            gross=getattr(r,f'gross{m}')/100
            pnl=sh*r.entry*gross-sh*r.entry*2*HS-cost
            opn.append(dict(date=date,sym=r.sym,side=r.side,xbar=getattr(r,f'xbar{m}'),risk=sh*(R+cps),notional=sh*entry,
                            pnl=pnl,gross_pct=gross*100,net_pct=pnl/(sh*entry)*100,R_net=pnl/(sh*(R+cps)),value=sh*entry))
        close_until(99)
        peak=max(peak,eq); mdd=max(mdd,(peak-eq)/peak)
    t=pd.DataFrame(trades); years=(pd.Timestamp('2026-11-24')-pd.Timestamp('2016-02-03')).days/365.25
    if t.empty: return dict(trades=0),t
    pos=t.pnl[t.pnl>0].sum(); neg=-t.pnl[t.pnl<0].sum()
    return dict(trades=len(t),per_year=len(t)/years,win=(t.pnl>0).mean()*100,before_pct=t.gross_pct.mean(),after_pct=t.net_pct.mean(),
        net_R=t.R_net.mean(),pf=pos/neg,end=eq,cagr=((eq/start)**(1/years)-1)*100,max_dd=mdd*100,avg_size=t.value.mean()),t
if __name__=='__main__':
    T=pd.read_pickle('T.pkl'); C=pd.read_pickle('C.pkl')
    rows=[]
    for name,(k,m) in PORTS.items():
        for lab,df in (('scanner',T),('random control',C)):
            for sh in (True,False):
                st,t=run(df,k,m,shorts=sh)
                rows.append(dict(portfolio=name,score=f'{k}/5',exit=['fixed','adaptive','half+runner'][m],entries=lab,
                                 mode='long+short' if sh else 'long only',**st))
                print(rows[-1],flush=True)
    for lab,df in (('scanner',T),('random control',C)):
        st,t=run(df,4,1,shorts=False,pilot=True)
        rows.append(dict(portfolio='Pilot',score='4/5',exit='adaptive',entries=lab,mode='long only',**st)); print(rows[-1],flush=True)
    pd.DataFrame(rows).to_csv('portfolios.csv',index=False)
    pd.set_option('display.width',250); pd.set_option('display.precision',3)
    print(pd.DataFrame(rows).to_string())
