import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from load import load
import pandas as pd, numpy as np
def build():
    a=load('live_l1'); b=load('live')
    extra=['vwap','avg_size','max_speed','bid_depth5','ask_depth5','depth_imb5','depth_imb10','book_levels','qspread_bps']
    b=b[['date','symbol','bar']+extra]
    g=a.merge(b,on=['date','symbol','bar'],how='left')
    g=g.sort_values(['symbol','date','bar']).reset_index(drop=True)
    gb=g.groupby(['symbol','date'],sort=False)
    lm=np.log(g.mid)
    for h in (5,15,30,60): g[f'ret_{h}']=lm-gb.mid.transform(lambda x: np.log(x).shift(h))
    rth=(g.tod>=570)&(g.tod<960)
    op=g[rth].groupby(['symbol','date']).mid.first().rename('open_mid')
    g=g.join(op,on=['symbol','date']); g['ret_open']=np.log(g.mid/g.open_mid)
    spy=g[g.symbol=='SPY'].set_index(['date','bar'])[['ret_5','ret_15','ret_30','ret_60','ret_open']].add_prefix('spy_')
    g=g.join(spy,on=['date','bar'])
    g['rel_15']=g.ret_15-g.spy_ret_15; g['rel_30']=g.ret_30-g.spy_ret_30
    gb=g.groupby(['symbol','date'],sort=False)
    g['imb5']=gb.l1_imb.transform(lambda x: x.rolling(5,min_periods=3).mean())
    g['spr_med30']=gb.spread_bps.transform(lambda x: x.rolling(30,min_periods=10).median().shift(1))
    g['sprrel']=g.spread_bps/g.spr_med30
    g['sprrel_l5']=gb.sprrel.shift(5)
    g['vol5']=gb.volume.transform(lambda x: x.rolling(5,min_periods=3).sum())
    g['vol_norm']=gb.volume.transform(lambda x: x.rolling(60,min_periods=20).mean().shift(5))*5
    g['volsurge']=g.vol5/g.vol_norm.replace(0,np.nan)
    g['speed_med']=gb.speed.transform(lambda x: x.expanding(15).median().shift(1))
    g['speed5']=gb.speed.transform(lambda x: x.rolling(5,min_periods=3).mean())
    g['speedrel']=g.speed5/g.speed_med.replace(0,np.nan)
    g['day_hi']=gb.mid.transform(lambda x: x.where(rth.loc[x.index]).cummax())
    g['day_lo']=gb.mid.transform(lambda x: x.where(rth.loc[x.index]).cummin())
    rs=g.reasons.fillna('')
    g['seg_gap']=rs.str.contains('gap'); g['seg_news']=rs.str.contains('news')
    g['is_etf']=g.symbol.isin(['SPY','QQQ','IWM','DIA'])
    return g
if __name__=='__main__':
    g=build(); g.to_pickle('/tmp/of/work/feat.pkl'); print(g.shape)
    print(g.groupby('date').tod.agg(['min','max']))
    print(g.reasons.str.extract(r'^(\w+)')[0].value_counts().head(20))
