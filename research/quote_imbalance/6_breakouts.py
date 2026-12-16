import pandas as pd,numpy as np,itertools
from trade import *
g=pd.read_pickle('feat.pkl')
gb=g.groupby(['symbol','date'],sort=False)
rth=(g.mins>=570)&(g.mins<960)
m=g.mid.where(rth)
g['m']=m; gb=g.groupby(['symbol','date'],sort=False)
prev=gb.m.shift(1)
def lvl(f): return gb.m.transform(f)
L={}
for n in (30,60,120):
    L[f'hi{n}']=lvl(lambda x: x.rolling(n,min_periods=n//2).max().shift(1)); L[f'lo{n}']=lvl(lambda x: x.rolling(n,min_periods=n//2).min().shift(1))
L['dayhi']=lvl(lambda x: x.expanding(20).max().shift(1)); L['daylo']=lvl(lambda x: x.expanding(20).min().shift(1))
for n in (15,30):
    orh=g[(g.mins>=570)&(g.mins<570+n)].groupby(['symbol','date']).mid.agg(['max','min'])
    j=g[['symbol','date']].join(orh,on=['symbol','date'])
    L[f'or{n}hi']=j['max'].where(g.mins>=570+n); L[f'or{n}lo']=j['min'].where(g.mins>=570+n)
# tight base: 30-min range small vs spread and vs day's range
rng30=(L['hi30']-L['lo30'])/g.mid; dayr=(L['dayhi']-L['daylo'])/g.mid
tight=(rng30<=0.35*dayr)&(dayr>0.02)
# vwap proxy: cumulative volume-weighted mid
pv=(g.m*g.volume.fillna(0)).groupby([g.symbol,g.date]).cumsum(); cv=g.volume.fillna(0).where(rth,0).groupby([g.symbol,g.date]).cumsum()
vw=(pv/cv.replace(0,np.nan)); L['vwap_up']=vw; L['vwap_dn']=vw
trig={}
for k in ('hi30','hi60','hi120','dayhi','or15hi','or30hi','vwap_up'): trig[k]=((g.m>L[k])&(prev<=L[k].shift(1).where(g.symbol==g.symbol.shift(1)))).fillna(False).values, 1
for k in ('lo30','lo60','lo120','daylo','or15lo','or30lo','vwap_dn'): trig[k]=((g.m<L[k])&(prev>=L[k].shift(1).where(g.symbol==g.symbol.shift(1)))).fillna(False).values, -1
trig['tight_up']=(trig['hi30'][0]&tight.fillna(False).values,1); trig['tight_dn']=(trig['lo30'][0]&tight.fillna(False).values,-1)
sp=g.spread_bps.values; base=((g.mins>=575)&g.obs).values
def conf(d):
    return {'none':np.ones(len(g),bool),'volsurge2':(g.volsurge>=2).values,'ofi':(np.sign(g.ofi5.fillna(0))==d).values,
            'imb':(np.sign(g.imb5.fillna(0))==d).values&(g.imb5.abs()>=.2).values,'depth':(np.sign(g.depth5.fillna(0))==d).values,
            'vol+imb':(g.volsurge>=2).values&(np.sign(g.imb5.fillna(0))==d).values,
            'spy_with':(np.sign(g.spy_ret_15.fillna(0))==d).values,
            'first_hour':(g.mins<630).values,'after_11':(g.mins>=660).values}
segs=['seg_all','seg_news','seg_gap','seg_gain','seg_lose']
rows=[]
for (k,(tm,d)),seg,(bn,(blo,bhi)),H,mode in itertools.product(trig.items(),segs,{'<50':(0,50),'50-150':(50,150)}.items(),[15,30,60],['follow','fade']):
    C=conf(d)
    for cn,cm in C.items():
        sig=base&tm&cm&g[seg].values&(sp>=blo)&(sp<bhi)&(g.mins.values<955-H)
        side=d if mode=='follow' else -d
        r=dict(trig=k,seg=seg,band=bn,H=H,mode=mode,conf=cn,side=side,sig=int(sig.sum()),n=0)
        if sig.sum()>=25:
            T=run(g,sig,np.full(len(g),float(side)),H=H); F=T[T.filled==1]
            des=F[F.date<='2026-12-11']; tst=F[F.date>'2026-12-11']
            r.update(summ(T)); r.update(design_net=des.net.mean()*1e4,design_n=len(des),test_net=tst.net.mean()*1e4,test_n=len(tst),names=F.symbol.nunique())
        rows.append(r)
R=pd.DataFrame(rows); R.to_csv('a6.csv',index=False)
pd.set_option('display.width',280); pd.set_option('display.max_rows',500)
V=R[R.n>=30]; print(len(R),'trials',len(V),'30+',(V.net_bps>0).sum(),'pos; long',((V.net_bps>0)&(V.side==1)).sum(),'of',(V.side==1).sum())
ok=V[(V.design_net>0)&(V.test_net>0)&(V.design_n>=10)&(V.test_n>=10)]; print(len(ok),'both halves +; long',(ok.side==1).sum())
cols=['trig','seg','band','H','mode','conf','side','n','gross_bps','net_bps','win','days_pos','t','design_net','test_net','names']
print(ok.sort_values('t',ascending=False).head(25)[cols].round(1).to_string())
print(ok[ok.side==1].sort_values('t',ascending=False).head(15)[cols].round(1).to_string())
print(V.groupby(['mode','side']).net_bps.agg(['count','median',lambda x:(x>0).mean()]).round(2))
print(V[(V.conf=='none')&(V.seg=='seg_all')&(V.band=='<50')&(V.H==30)][cols].round(1).to_string())
