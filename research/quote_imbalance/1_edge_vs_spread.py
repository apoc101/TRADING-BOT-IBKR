from load import *
df=load()
r=df[df.rth&df.l1_imb.notna()&(df.spread_bps>0)&(df.spread_bps<2000)&(df.mid>=1)].copy()
for h in (1,5,15): r.loc[r[f'fwd_{h}'].abs()>0.3,f'fwd_{h}']=np.nan
r['sb']=pd.cut(r.spread_bps,[0,5,20,50,100,200,2000],labels=['<5','5-20','20-50','50-100','100-200','200+'])
r['ab']=pd.cut(r.l1_imb.abs(),[-.01,.2,.4,.6,.8,.9,1.0])
r['dir']=np.sign(r.l1_imb)
for h in (1,5,15):
    r[f'g{h}']=r.dir*r[f'fwd_{h}']*1e4
    r[f'n{h}']=r[f'g{h}']-(r.spread_bps+r[f'spr_{h}'])/2
pd.set_option('display.width',250)
print('rows',len(r),'name-days',r.groupby(['symbol','date']).ngroups)
print(r.groupby('sb',observed=True).agg(rows=('g1','size'),spread=('spread_bps','median'),g1=('g1','mean'),g5=('g5','mean'),g15=('g15','mean'),n1=('n1','mean'),n5=('n5','mean')).round(1))
print(r[r.l1_imb.abs()>=.6].groupby('sb',observed=True).agg(rows=('g1','size'),spread=('spread_bps','median'),g1=('g1','mean'),g5=('g5','mean'),g15=('g15','mean'),n1=('n1','mean'),n5=('n5','mean'),n15=('n15','mean')).round(1))
print(r.groupby('ab',observed=True).agg(rows=('g1','size'),g1=('g1','mean'),g5=('g5','mean'),g15=('g15','mean'),n1=('n1','mean')).round(1))
# edge relative to spread
r['g1s']=r.g1/r.spread_bps; r['g5s']=r.g5/r.spread_bps
print(r[r.l1_imb.abs()>=.6].groupby('sb',observed=True)[['g1s','g5s']].mean().round(3))
