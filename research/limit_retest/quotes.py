"""Limit-order retest on RECORDED QUOTES (order-flow recorder pool, 1-min L1 snapshots), 21 Dec 2026.

Two parts, same fill model:
  1. calibration: for random decision minutes in every stock-day, compare buying at the ask (market) with resting
     a buy limit at the bid for up to W minutes, by spread band: fill rate, move after filled vs missed decisions,
     net per decision. This is the adverse-selection measurement the daily-bar model can't make.
  2. batch-1 order-flow ideas (A, B, D, E of research/orderflow_ideas/ideas.py, 18 Dec) re-run with limit entry
     (rest at the bid, W minutes, missed otherwise) and either a market exit at the bid or a limit exit at the ask
     (5 minutes, then market).

Fill model (conservative queue): a resting buy at price L fills only when a LATER minute snapshot shows the bid
below L or the ask at/below L (our price level was cleared). Fills that happen while the quote stays put (a seller
hits us and the bid holds) are not counted, so adverse selection is if anything overstated. Fees: IBKR Tiered on
$600, taker 0.0032/share exchange+clearing, maker 0.0002 (rebate not credited).

Needs /tmp/of/work/feat.pkl from research/orderflow_ideas (fetch.sh, feat.py).
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'orderflow_ideas'))
import numpy as np, pandas as pd

DESIGN = ['2026-12-09', '2026-12-10', '2026-12-11', '2026-12-14']
STAKE = 600


def leg(px, xfee):
    sh = np.maximum(1, np.floor(STAKE / px)); val = sh * px
    comm = np.minimum(np.maximum(0.35, 0.0035 * sh), 0.01 * val)
    return (comm + xfee * sh) / val


def arrays(g):
    mid = g.mid.values; s = g.spread_bps.values / 1e4
    return dict(mid=mid, ask=mid * (1 + s / 2), bid=mid * (1 - s / 2), tod=g.tod.values,
                key=(g.symbol + '|' + g.date).to_numpy(), n=len(g), spr=g.spread_bps.values)


def rest_buy(A, e, W):
    """Resting buy at bid[e]; returns (fill index, price) or (None, None)."""
    L = A['bid'][e]
    if not np.isfinite(L):
        return None, None
    for j in range(e + 1, min(e + 1 + W, A['n'])):
        if A['key'][j] != A['key'][e] or A['tod'][j] > 958:
            break
        if A['bid'][j] < L - 1e-9 or A['ask'][j] <= L + 1e-9:
            return j, L
    return None, None


def exit_at(A, k, H, how, exit_by=958):
    x = k + H
    while x >= A['n'] or A['key'][x] != A['key'][k] or A['tod'][x] > exit_by:
        x -= 1
    if x <= k:
        return None, None, None
    if how == 'market':
        return x, A['bid'][x], 'taker'
    L = A['ask'][x]                                  # limit sell at the ask, 5 minutes, then market
    for j in range(x + 1, min(x + 6, A['n'])):
        if A['key'][j] != A['key'][k] or A['tod'][j] > exit_by:
            break
        if A['ask'][j] > L + 1e-9 or A['bid'][j] >= L - 1e-9:
            return j, L, 'maker'
        last = j
    j = min(x + 5, A['n'] - 1)
    while A['key'][j] != A['key'][k] or A['tod'][j] > exit_by:
        j -= 1
    return j, A['bid'][j], 'taker'


def trades(g, A, sig, H, entry, exitw, W=5, last_entry=945):
    out = []; busy = -1
    for t in np.flatnonzero(sig.values):
        if t <= busy or A['tod'][t] >= last_entry or A['tod'][t] < 570:
            continue
        e = t + 1
        if e >= A['n'] or A['key'][e] != A['key'][t] or not np.isfinite(A['mid'][e]):
            continue
        if entry == 'market':
            k, px, fin = e, A['ask'][e], 'taker'
        else:
            k, px = rest_buy(A, e, W); fin = 'maker'
        # what a market buy at e would have made over the same horizon (for missed / filled comparison)
        xm, pxm, _ = exit_at(A, e, H, 'market')
        mkt_net = (pxm / A['ask'][e] - 1 - 2 * leg(A['ask'][e], 0.0032)) if xm is not None else np.nan
        if k is None:
            out.append((g.date.iat[t], g.symbol.iat[t], A['tod'][t], False, np.nan, np.nan, mkt_net, A['spr'][e]))
            busy = e + W; continue
        x, xp, xfin = exit_at(A, k, H, exitw)
        if x is None or not np.isfinite(xp):
            continue
        gross = np.log(A['mid'][x] / A['mid'][e])
        net = xp / px - 1 - leg(px, 0.0032 if fin == 'taker' else 0.0002) - leg(xp, 0.0032 if xfin == 'taker' else 0.0002)
        out.append((g.date.iat[t], g.symbol.iat[t], A['tod'][t], True, gross, net, mkt_net, A['spr'][e]))
        busy = x
    return pd.DataFrame(out, columns=['date', 'symbol', 'tod', 'filled', 'gross', 'net', 'mkt_net', 'spr'])


def summ(tr):
    if len(tr) == 0:
        return dict(signals=0, fills=0, fill_rate=np.nan, net=np.nan, t=np.nan, days_pos='0/0', des_net=np.nan,
                    chk_net=np.nan, chk_n=0, filled_mkt_net=np.nan, missed_mkt_net=np.nan)
    tr = tr.assign(filled=tr.filled.astype(bool))
    f = tr[tr.filled]; m = tr[~tr.filled]
    def st(x):
        if len(x) < 2:
            return np.nan, np.nan, f"0/0"
        dm = x.groupby('date').net.mean()
        t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 1 and dm.std() > 0 else np.nan
        return x.net.mean() * 100, t, f"{(dm > 0).sum()}/{len(dm)}"
    a = st(f); d = st(f[f.date.isin(DESIGN)]); c = st(f[~f.date.isin(DESIGN)])
    return dict(signals=len(tr), fills=len(f), fill_rate=len(f) / max(len(tr), 1), net=a[0], t=a[1], days_pos=a[2],
                des_net=d[0], chk_net=c[0], chk_n=int((~f.date.isin(DESIGN)).sum()),
                filled_mkt_net=f.mkt_net.mean() * 100 if len(f) else np.nan,
                missed_mkt_net=m.mkt_net.mean() * 100 if len(m) else np.nan)


def main():
    g = pd.read_pickle('/tmp/of/work/feat.pkl')
    A = arrays(g)
    base = (~g.is_etf) & (g.mid >= 1) & (g.spread_bps <= 200) & (g.tod >= 575)
    bands = {'tight<30': g.spread_bps < 30, 'mid30-100': (g.spread_bps >= 30) & (g.spread_bps < 100),
             'wide100-200': g.spread_bps >= 100}
    out = {}
    # ---- 1. calibration: every 7th minute of every stock-day as a "buy now" decision
    rng = np.random.default_rng(3)
    dec = base & pd.Series(rng.random(len(g)) < 1 / 7, index=g.index)
    rows = []
    for bn, bm in bands.items():
        for H in (15, 60):
            for W in (5, 15):
                tr = trades(g, A, (dec & bm).fillna(False), H, 'rest', 'market', W)
                mk = trades(g, A, (dec & bm).fillna(False), H, 'market', 'market', W)
                s = summ(tr); s.update(band=bn, H=H, W=W, market_net=mk[mk.filled].net.mean() * 100, market_n=int(mk.filled.sum()))
                rows.append(s)
    cal = pd.DataFrame(rows)
    out['calibration'] = cal
    # ---- 2. batch-1 ideas with limit execution (signal definitions copied from orderflow_ideas/ideas.py)
    I = {}
    for X in (0.015, 0.03):
        dip = g.ret_15 <= -X
        I[f'A_absorb_dip{int(X * 1000) / 10}'] = dip & (g.imb5 >= 0.25) & (g.l1_imb > 0)
    fl = g.spy_ret_15 <= -0.0025
    I['B_leader_in_flush'] = fl & (g.rel_15 >= 0.01) & (g.imb5 > 0)
    cap = (g.ret_15 <= -0.03) & (g.speedrel >= 2)
    I['D_capitulation_flip'] = cap & (g.ret > 0) & (g.l1_imb > 0.2)
    wid = g.sprrel_l5 >= 1.8
    I['E_spread_normalised'] = wid & (g.sprrel <= 1.1) & (g.imb5 > 0)
    rows = []
    for name, sig in I.items():
        for H in (15, 30, 60):
            for bn, bm in bands.items():
                for ex in ('market', 'limit'):
                    tr = trades(g, A, (sig & base & bm).fillna(False), H, 'rest', ex, 5)
                    s = summ(tr); s.update(idea=name, H=H, band=bn, exit=ex); rows.append(s)
    ideas = pd.DataFrame(rows)
    out['ideas'] = ideas
    pd.set_option('display.width', 250)
    print(cal.round(3).to_string())
    print(ideas.round(2).to_string())
    print('signal versions', len(ideas))
    od = sys.argv[1] if len(sys.argv) > 1 else '/tmp/of/work'
    os.makedirs(od, exist_ok=True)
    cal.to_csv(os.path.join(od, 'quotes_calibration.csv'), index=False)
    ideas.to_csv(os.path.join(od, 'quotes_batch1_limit.csv'), index=False)


if __name__ == '__main__':
    main()
