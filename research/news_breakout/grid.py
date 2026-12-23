import pandas as pd,numpy as np,itertools,sys
sys.path.insert(0,'/home/user/qi'); from trade import fee
T=pd.read_pickle('triggers.pkl'); nd=pd.read_pickle('namedays.pkl')[['day','symbol','adv','pc','n_news','headline']]
T=T.merge(nd,on=['day','symbol']); T=T[T.first30&(T.ps>=20)&(T.ps<400)].reset_index(drop=True)
T['gap']=T.open/T.pc-1; T['relvol']=T.cdv/T.adv; T['feod']=T.close_eod/T.px-1
fe=np.array([fee(p,600,False) for p in T.px]); cost=T.ps.values/2e4+2*fe     # exit crosses half the spread; entry print taken as the ask
hd=T.headline.fillna('').str.lower()
T['ntype']=np.select([hd.str.contains('earnings|quarter|results|revenue|guidance|eps'),hd.str.contains('fda|trial|phase|clinical|patient|approval|study'),
    hd.str.contains('contract|agreement|partner|award|order|collaborat|launch|deal'),hd.str.contains('offering|private placement|registered direct|warrant|atm|notes'),
    hd.str.contains('rating|price target|upgrade|downgrade|initiat|maintain|coverage|analyst')],['earnings','clinical','deal','offering','analyst'],'other')
T['news_lag']=np.where(T.news_today,T.k-T.news_min,9999)
T.to_pickle('grid_trades.pkl')
H={'5':'f5','15':'f15','30':'f30','60':'f60','120':'f120','eod':'feod'}
net={h:(T[c].values-cost) for h,c in H.items()}
des=(T.day<'2026-09-01').values
C=dict(
 band={'20-50':(T.ps<50).values,'50-150':((T.ps>=50)&(T.ps<150)).values,'150-400':(T.ps>=150).values},
 gap={'any':np.ones(len(T),bool),'5%+':(T.gap>=.05).values,'10%+':(T.gap>=.10).values,'20%+':(T.gap>=.20).values},
 up={'any':np.ones(len(T),bool),'3%+':(T.ret_open>=.03).values,'10%+':(T.ret_open>=.10).values},
 relvol={'any':np.ones(len(T),bool),'0.5x+':(T.relvol>=.5).values,'2x+':(T.relvol>=2).values},
 surge={'any':np.ones(len(T),bool),'2x+':(T.volsurge>=2).values,'4x+':(T.volsurge>=4).values},
 tod={'any':np.ones(len(T),bool),'first_hour':(T.k<60).values,'midday':((T.k>=60)&(T.k<270)).values,'late':(T.k>=270).values},
 nth={'any':np.ones(len(T),bool),'first':(T.nth==1).values},
 news={'any':np.ones(len(T),bool),'today':T.news_today.values,'fresh60':(T.news_lag<=60).values,'earnings':(T.ntype=='earnings').values,'clinical':(T.ntype=='clinical').values,'deal':(T.ntype=='deal').values,'offering':(T.ntype=='offering').values,'analyst':(T.ntype=='analyst').values},
)
def st(x):
    x=x[np.isfinite(x)]; n=len(x)
    return (n,x.mean()*1e4,x.mean()/(x.std(ddof=1)/np.sqrt(n))) if n>2 else (n,np.nan,np.nan)
rows=[]
keys=list(C); 
for combo in itertools.product(*[C[k].items() for k in keys]):
    m=np.ones(len(T),bool)
    for _,mm in combo: m&=mm
    if (m&des).sum()<40: continue
    for h in H:
        if combo[5][0]=='late' and h in('120',): continue
        a=st(net[h][m&des]); b=st(net[h][m&~des]); g=st(T[H[h]].values[m])
        rows.append(dict(**{k:c[0] for k,c in zip(keys,combo)},H=h,dn=a[0],dnet=a[1],dt=a[2],hn=b[0],hnet=b[1],ht=b[2],gross=g[1]))
R=pd.DataFrame(rows); R.to_csv('grid.csv',index=False)
pd.set_option('display.width',260); pd.set_option('display.max_rows',200)
print(len(R),'versions;',(R.dnet>0).sum(),'design net+;',((R.dnet>0)&(R.hnet>0)).sum(),'both+;',((R.dt>2)).sum(),'design t>2;',((R.dt>2)&(R.hnet>0)&(R.hn>=30)).sum(),'t>2 and holdout+')
print(R[(R.dt>2)&(R.hn>=30)].sort_values('dt',ascending=False).head(30).round(2).to_string())
print(R[(R.dn>=200)&(R.hn>=100)].sort_values('dnet',ascending=False).head(15).round(2).to_string())
print('gross>0 share',(R.gross>0).mean())
