import pickle,numpy as np,pandas as pd
T=pickle.load(open('final_trades.pkl','rb'))
def sim(df,start,size_frac=0.2,maxopen=4,since='2016',until='2027',minsz=0):
    df=df[(df.entry>=since)&(df.entry<until)].sort_values(['entry','run'],ascending=[True,False])
    eq=start; open_=[]; curve=[]; taken=0; peak=start; mdd=0
    for _,r in df.iterrows():
        # close trades exited before this entry
        for o in sorted([o for o in open_ if o[0]<r.entry]):
            eq+=o[1]; open_.remove(o); peak=max(peak,eq); mdd=max(mdd,1-eq/peak); curve.append((o[0],eq))
        if len(open_)>=maxopen or eq<=100: continue
        sz=eq*size_frac
        open_.append((r.exit,sz*r.net)); taken+=1
    for o in sorted(open_): eq+=o[1]; peak=max(peak,eq); mdd=max(mdd,1-eq/peak); curve.append((o[0],eq))
    return eq,taken,mdd,curve
rows=[];curves={}
for name,df in T.items():
    for per,s,u,yrs in [('2016-2021 design','2016','2022',6),('2022-Nov 2026 test','2022','2027',4.9)]:
        for start in [1270,2500]:
            eq,n,mdd,c=sim(df,start,since=s,until=u)
            rows.append(dict(strategy=name,period=per,start=start,end=round(eq),trades=n,cagr=((eq/start)**(1/yrs)-1)*100,maxdd=mdd*100))
            if start==2500: curves[(name,per)]=c
R=pd.DataFrame(rows); pd.set_option('display.width',200); print(R.round(1).to_string())
pickle.dump(curves,open('curves.pkl','wb'))
