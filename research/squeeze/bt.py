import pickle,numpy as np,pandas as pd,sys
D=pickle.load(open('daily.pkl','rb'))
RUN=float(sys.argv[1]) if len(sys.argv)>1 else 1.0   # +100% in 10d
LOOK=10; MINDV=5e6
ev=[]
for s,(d,a) in D.items():
    o,h,l,c,v=a.T
    n=len(c)
    if n<LOOK+5: continue
    dv=c*v
    last=-999
    for t in range(LOOK,n-1):
        if (d[t]-d[t-LOOK]).astype(int)>20: continue
        base=c[t-LOOK:t].min()
        if base<=0: continue
        r=c[t]/base-1
        if r>=RUN and dv[t]>=MINDV and t-last>30:
            # trailing liquidity check: 20d median dollar vol pre-run (not required)
            ev.append((s,t,base,r)); last=t
print('events',len(ev),file=sys.stderr)
pickle.dump(ev,open(f'events_{RUN}.pkl','wb'))
