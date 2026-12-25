import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
"""Mirror of 6_events.py: the first minute a stock closes X% BELOW its open (X = 10/20/30%). Buy the next bar's open."""
import numpy as np, pandas as pd
D=WORK+""
SPREAD_COEF=(11.89092653,0.07239949,-0.32155773,-0.19047288,-0.14069773)
def fee(px,stake=600.0):
    sh=np.maximum(1.0,np.floor(stake/px)); val=sh*px
    return (np.minimum(np.maximum(0.35,0.0035*sh),0.01*val)+0.0032*sh)/val
sd=pd.read_parquet(D+"faller_days2.parquet").reset_index(drop=True)
z=np.load(D+"f_arr.npz"); o,h,l,c,v=(z[k] for k in "ohlcv")
news=np.load(D+"f_news_min.npy"); k8=np.load(D+"f_k8_min.npy")
N=len(sd); R=np.arange(N)
have=np.isfinite(c)
cf=pd.DataFrame(c).ffill(axis=1).to_numpy(); ob=pd.DataFrame(o).bfill(axis=1,limit=4).to_numpy()
first=np.where(have[:,:6].any(1),have[:,:6].argmax(1),-1)
open0=np.where(first>=0,o[R,np.maximum(first,0)],np.nan)
vz=np.nan_to_num(v); cumv=vz.cumsum(1); cdv=(vz*np.nan_to_num(c)).cumsum(1)
with np.errstate(invalid="ignore",divide="ignore"): vwap=cdv/cumv
rh=np.fmax.accumulate(np.where(np.isfinite(h),h,-np.inf),1)
lastk=pd.Series(np.where(have.any(1),389-have[:,::-1].argmax(1),0)).groupby(sd.day.to_numpy()).transform("max").to_numpy()
# next-day legs from the daily panel
S="/mnt/project-files/autolab/cache/"
ix=np.load(S+"panel-2026-12-16-index.npz",allow_pickle=True); dates=pd.to_datetime(ix["dates"]); syms=list(ix["symbols"])
a=int(np.flatnonzero(dates>=pd.Timestamp("2024-12-01"))[0])
op=pd.DataFrame(np.load(S+"panel-2026-12-16-open.npz")["a"][a:],index=dates[a:],columns=syms)
cl=pd.DataFrame(np.load(S+"panel-2026-12-16-close.npz")["a"][a:],index=dates[a:],columns=syms)
di=cl.index.get_indexer(pd.to_datetime(sd.day)); ci=cl.columns.get_indexer(sd.symbol)
on=(op.shift(-1)/cl-1).to_numpy()[di,ci]; n1=(cl.shift(-1)/cl-1).to_numpy()[di,ci]; n3=(cl.shift(-3)/cl-1).to_numpy()[di,ci]
def at(x,k): return x[R,np.clip(k,0,389)]
out=[]
for X in (0.10,0.20,0.30):
    hit=have&(c<=(open0*(1-X))[:,None]); ok=hit.any(1)&np.isfinite(open0)
    k=hit.argmax(1); ke=k+1; ok&=(ke<=lastk-15)
    px=at(ob,ke); ok&=np.isfinite(px)&(px>=1.0)
    half=have&(c<=(open0*(1-X/2))[:,None]); kh=half.argmax(1)
    e=pd.DataFrame({"i":R,"X":X,"day":sd.day,"symbol":sd.symbol,"k":k,"px":px})
    for m in (5,15,30,60,120): e[f"f{m}"]=at(cf,np.minimum(ke+m,lastk))/px-1
    fc=cf[R,lastk]/px-1; e["fclose"]=fc
    e["fon"]=(1+fc)*(1+on)-1; e["f1d"]=(1+fc)*(1+n1)-1; e["f3d"]=(1+fc)*(1+n3)-1
    idx=np.minimum(ke[:,None]+np.arange(61)[None,:],lastk[:,None])
    e["mfe60"]=np.take_along_axis(np.where(np.isfinite(h),h,-np.inf),idx,1).max(1)/px-1
    e["mae60"]=np.take_along_axis(np.where(np.isfinite(l),l,np.inf),idx,1).min(1)/px-1
    e["gap"]=open0/sd.raw_pc.to_numpy()-1
    e["cdv"]=at(cdv,k); e["adv"]=sd.adv.to_numpy(); e["relvol"]=e.cdv/e.adv; e["pace"]=e.relvol/((k+1)/390.0)
    e["speed"]=k-kh
    e["r1"]=at(c,k)/at(cf,k-1)-1; e["r5"]=at(c,k)/at(cf,k-5)-1; e["r15"]=at(c,k)/at(cf,k-15)-1
    e["high_vs_open"]=at(rh,k)/open0-1
    e["vwap_dist"]=at(c,k)/at(vwap,k)-1
    e["vol5_share"]=(at(cumv,k)-np.where(k>=5,at(cumv,k-5),0))/at(cumv,k)
    e["price"]=at(c,k)
    for nm,arr in (("news",news),("k8",k8)):
        aa=np.where(arr<=k[:,None],arr,np.nan)
        e[nm]=np.isfinite(aa).any(1); e[nm+"_intraday"]=(aa>=0).any(1)
    sp=np.exp(SPREAD_COEF[0]+SPREAD_COEF[1]*np.log(px)+SPREAD_COEF[2]*np.log(np.maximum(e.adv.fillna(e.cdv),1))+SPREAD_COEF[3]*np.log1p(e.cdv)+SPREAD_COEF[4]*np.log1p(ke))
    e["spread_bps"]=sp; e["cost"]=np.minimum(sp,300)/1e4+2*fee(px)
    for col in ("ret1","ret5","ret20","ret60","hi252","relvol_prev","rise_prev","vol20","rises20"): e[col]=sd[col].to_numpy()
    out.append(e[ok])
ev=pd.concat(out,ignore_index=True).replace([np.inf,-np.inf],np.nan); ev=ev[ev.cdv>=2.5e5]
ev.to_parquet(D+"f_events.parquet"); print(ev.groupby("X").size())
