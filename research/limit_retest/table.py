"""Verdict table for the limit-order retest: each limit run vs market execution of the SAME signals on today's panel.
    python research/limit_retest/table.py [results.jsonl] [fills.json] [out.csv]"""
import json, sys
import pandas as pd
src = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/limit-retest/results.jsonl'
fsrc = sys.argv[2] if len(sys.argv) > 2 else '/mnt/project-files/limit-retest/fills.json'
fills = json.load(open(fsrc))
rows = {}
for x in open(src):
    r = json.loads(x)
    if r.get('verdict') != 'SKIPPED':
        rows[(r['base'], r['tier'], r['mode'])] = r
GATES = ['trades', 'pass_mark', 'steady', 'random', 'matched', 'luck', 'account', 'worst_fall']
out = []
for (b, t, m), r in rows.items():
    f = fills.get(f'{b}|{t}|{m}') or {}
    if 'book' in f:          # books: same settings, market vs limit, 2021 to the holdout
        bks = list(f['book'].values())         # every setting the walk-forward used, run both ways
        gain = sum(x[m]['net'] - x['market']['net'] for x in bks) / len(bks)
        mkt_net = None if r.get('oos_net') is None else r['oos_net'] - gain
        fr = sum(x[m]['n'] for x in bks) / max(sum(x['market']['n'] for x in bks), 1)
        miss = None
    else:
        mkt_net, fr, miss = f.get('net_all_signals_market'), f.get('fill_rate'), f.get('net_missed_trades_market')
    g = r.get('gates') or {}
    failed = [k for k in GATES if g.get(k) is False]
    lim = r.get('oos_net')
    out.append({'set': r['set'], 'idea': b, 'tier': t, 'mode': m, 'verdict': r['verdict'],
                'failed_gates': ','.join(failed) if failed else ('none (holdout not opened)' if r['verdict'] == 'WATCH' else ''),
                'trades': r.get('oos_trades'),
                'limit_net%': None if lim is None else round(100 * lim, 2),
                'market_same_signals_net%': None if mkt_net is None else round(100 * mkt_net, 2),
                'gain%': None if (lim is None or mkt_net is None) else round(100 * (lim - mkt_net), 2),
                'fill_rate': None if fr is None else round(fr, 2),
                'missed_at_market%': None if miss is None else round(100 * miss, 2),
                'dsr': None if r.get('dsr') is None else round(r['dsr'], 3)})
d = pd.DataFrame(out).sort_values(['set', 'idea', 'tier', 'mode'])
pd.set_option('display.width', 260); pd.set_option('display.max_rows', 200); pd.set_option('display.max_colwidth', 40)
print(d.to_string(index=False))
if len(sys.argv) > 3:
    d.to_csv(sys.argv[3], index=False)
