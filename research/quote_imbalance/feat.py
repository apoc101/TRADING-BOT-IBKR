import pandas as pd,numpy as np
def build(path='grid.pkl'):
    g=pd.read_pickle(path).sort_values(['symbol','date','bar']).reset_index(drop=True)
    k=[g.symbol,g.date]; gb=g.groupby(['symbol','date'],sort=False)
    lm=np.log(g.mid)
    for h in (5,15,60): g[f'ret_{h}']=lm-gb.mid.transform(lambda x: np.log(x).shift(h))
    rth=(g.mins>=570)&(g.mins<960)
    op=g[rth].groupby(['symbol','date']).mid.first().rename('open_mid')
    g=g.join(op,on=['symbol','date']); g['ret_open']=np.log(g.mid/g.open_mid)
    spy=g[g.symbol=='SPY'].set_index('bar')[['ret_15','ret_60','ret_open']].add_prefix('spy_')
    g=g.join(spy,on='bar'); g['rel_15']=g.ret_15-g.spy_ret_15; g['rel_60']=g.ret_60-g.spy_ret_60
    gb=g.groupby(['symbol','date'],sort=False)
    r5=lambda c,f='mean': gb[c].transform(lambda x: getattr(x.rolling(5,min_periods=2),f)())
    g['imb5']=r5('l1_imb'); g['depth5']=r5('depth_imb5'); g['depth10_5']=r5('depth_imb10')
    g['ofi5']=r5('ofi_norm','sum'); g['timb5']=r5('trade_imb'); g['block5']=r5('block_share')
    v5=r5('volume','sum'); v30=gb.volume.transform(lambda x: x.rolling(30,min_periods=10).sum().shift(5))
    g['volsurge']=v5/(v30/6).replace(0,np.nan)
    sp5=r5('speed'); spn=gb.speed.transform(lambda x: x.expanding(15).median().shift(1))
    g['speedrel']=sp5/spn.replace(0,np.nan)
    g['sprrel']=g.spread_bps/g.spr_med15
    g['book_tape']=np.sign(g.depth5.fillna(0))*np.sign(g.timb5.fillna(0))*np.minimum(g.depth5.abs(),g.timb5.abs()).fillna(0)*np.sign(g.depth5.fillna(0))
    rs=g.reasons.fillna('')
    g['seg_news']=rs.str.contains('news'); g['seg_gap']=rs.str.contains('gap pm|gap')
    g['seg_gain']=rs.str.contains('TOP_PERC_GAIN'); g['seg_lose']=rs.str.contains('TOP_PERC_LOSE')
    g['seg_earn']=rs.str.contains('earnings'); g['seg_all']=True
    return g
if __name__=='__main__':
    g=build(); g.to_pickle('feat.pkl'); print(g.shape)
