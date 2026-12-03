import pickle,numpy as np,pandas as pd,sys,itertools
D=pickle.load(open('daily.pkl','rb'))
RAW=pickle.load(open('rawclose.pkl','rb')) if __import__('os').path.exists('rawclose.pkl') else {}
POS=500.0
def slip_for(px):
    return 0.0025 if px>=10 else 0.005 if px>=3 else 0.01 if px>=1 else 0.02
def comm(px,val):
    sh=max(1,val/px); c=max(0.35,0.0035*sh)+0.003*sh
    return min(c,0.01*val)
def borrow_rate(px,run,mode):
    if mode=='zero': return 0
    if mode=='low': return 0.25
    if mode=='high': return 2.0
    return 1.0 if (px<5 or run>=2) else 0.5   # base
def rawpx(s,t,adj):
    r=RAW.get(s)
    return r[t] if r is not None and t<len(r) and r[t]>0 else adj
def trade(s,t_ev,base,run,entry,N=2,cap=None,stop_mode='peak',stop_pct=0.3,tgt=None,hold=10,still=0.5,maxwait=60,bmode='base',e_force=None,stopfrac=None):
    d,a=D[s]; o,h,l,c,v=a.T; n=len(c)
    if e_force is not None:
        e=e_force; H=h[max(0,e-11):e].max()
    elif entry=='spike':
        e=t_ev+1; H=h[t_ev-10:t_ev+1].max()
    else:
        e=None
        for k in range(t_ev+1,min(n-1,t_ev+maxwait)+1):
            seg=h[t_ev-10:k]; p=t_ev-10+int(seg.argmax())
            if c[k-1] < base*(1+still*run): break   # already given back too much
            if k-1-p>=N:
                if entry=='stall_red' and not (c[k-1]<c[k-2]): continue
                e=k; H=seg.max(); break
        if e is None: return None
    if e>=n: return None
    ep=o[e]
    if ep<=0: return None
    if stopfrac is not None: stop=ep*(1+stopfrac)
    elif stop_mode=='peak':
        stop=max(H*1.02, ep*1.05)
        if cap: stop=min(stop,ep*(1+cap))
    else: stop=ep*(1+stop_pct)
    px=rawpx(s,e,ep); sl=slip_for(px)
    fill_in=ep*(1-sl)
    x=None; reason='time'
    last=min(n-1,e+hold-1)
    for k in range(e,last+1):
        if k>e and (d[k]-d[k-1]).astype(int)>7: k=k-1; x=c[k]; reason='datagap'; break
        if k>e and o[k]>=stop: x=o[k]; reason='gapstop'; break
        if h[k]>=stop: x=max(stop,o[k]) if k>e else stop; reason='stop'; break
        if tgt is not None and l[k]<=ep*(1-tgt): x=min(ep*(1-tgt),o[k]) if k>e else ep*(1-tgt); reason='tgt'; break
    else:
        k=last; x=c[k]
    xin=x*(1+sl)
    days=(d[k]-d[e]).astype(int)+1
    gross=(fill_in-xin)/fill_in
    br=borrow_rate(px,run,bmode)*days/360
    cm=(comm(px,POS)+comm(px*x/ep,POS*x/ep))/POS
    net=gross-br-cm
    return dict(sym=s,ev=str(d[t_ev]),entry=str(d[e]),exit=str(d[k]),e=e,ep=ep,px=px,run=run,stopfrac=stop/ep-1,
                exitpx=x,reason=reason,days=int(days),raw_ret=(ep-x)/ep,gross=gross,borrow=br,comm=cm,net=net)
