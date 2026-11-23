"""James's ratchet: at the target do not sell; the selling level steps up 0.5 points at a time with the price and
never comes down. Sell when the price falls back to the last step reached (target 1.5: reaches 2.3, falls to 2.0 -> sold at 2.0).
15-minute bars cannot show the path inside a bar, so two readings:
  best case: the step reached is taken from each bar's HIGH (assumes the price ran to the high without first touching the level);
  cautious:  the step reached is taken from each bar's CLOSE.
A bar is sold at the level if it closes below it (touch bar) or its low reaches it (later bars)."""
import numpy as np, pandas as pd, warnings, runpy, io, contextlib
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
with contextlib.redirect_stdout(io.StringIO()):
    M=runpy.run_path('research/intraday_vwap/11_entry_time_windows.py')
signals,COST=M['signals'],M['COST']; STEP=0.005
def step(x,tp): return tp+np.floor((x-tp)/STEP+1e-9)*STEP
def res(ev,tp,sl,mode=None,inc=STEP):
    tp=tp/100; out=[]
    for sc,b,o,h,l,di in ev:
        stop=-sl/100; lvl=None
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            c=o[k+1]   # close of bar k ~ open of bar k+1
            if lvl is None:
                if l[k]<=stop: r=min(stop,o[k]) if k>0 else stop; break
                if h[k]>=tp:
                    if mode is None: r=max(tp,o[k]) if k>0 else tp; break
                    ref=h[k] if mode=='best' else c
                    if c<tp: r=tp; break                      # touched and fell back inside the bar: sold at the target
                    lvl=tp+np.floor((ref-tp)/inc+1e-9)*inc
                    if c<lvl: r=lvl; break                    # best case: ran to the high, fell back to the last step
            else:
                if o[k]<=lvl: r=o[k]; break
                if l[k]<=lvl and mode=='cautious': r=lvl; break
                ref=h[k] if mode=='best' else c
                new=max(lvl,tp+np.floor((ref-tp)/inc+1e-9)*inc)
                if mode=='best':
                    if c<new: r=new; break                    # rose to the high first, then back to the newest step
                    if l[k]<=lvl and new==lvl: r=lvl; break
                lvl=new
        out.append(r)
    return np.array(out)
ev=signals(3,21); sc=np.array([e[0] for e in ev]); rows=[]
for band,m in [('70+',sc>=70),('all scores',sc>-1)]:
    for tp,sl in [(1.5,4),(2.5,2.5),(5,2.5)]:
        g0,gb,gc=[res(ev,tp,sl,md)[m] for md in (None,'best','cautious')]
        rows.append(dict(score=band,target=tp,stop=sl,trades=int(m.sum()),reached=int((g0>=tp/100-1e-9).sum()),sell_at_target=(g0.mean()-COST)*100,ratchet_cautious=(gc.mean()-COST)*100,ratchet_best=(gb.mean()-COST)*100,
                         cautious_better=int((gc>g0+1e-9).sum()),cautious_worse=int((gc<g0-1e-9).sum()),avg_sale_when_reached_cautious=gc[g0>=tp/100-1e-9].mean()*100,avg_sale_best=gb[g0>=tp/100-1e-9].mean()*100))
print(pd.DataFrame(rows).round(2).to_string(index=False))
