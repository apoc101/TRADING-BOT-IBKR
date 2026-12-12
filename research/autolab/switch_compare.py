"""Compare switcher versions on the 5-slot account (benchmark deposit schedule): to date and to end Nov 2025."""
import sys; sys.path.insert(0, "/home/user/trading-bot-ibkr/research/autolab")
from data import build_panel, funds
from engine import Market
import switchbook as sb, switch_capped as sc, deposit_sim as ds
mkt = Market(build_panel(7.0), funds())
L = ("vix", "spy_trend", "movers")
books = {"v1 hold to the end": sb.book(mkt, 0.005, L, 3),
         "v6 skip at open (both, 10%)": sb.book(mkt, 0.005, L, 3, open_chk="both", open_x=0.10),
         "v7 re-rank at open": sb.book(mkt, 0.005, L, 3, open_rank="minus", open_w=0.5),
         "v8 trailing profit-take 2x": sb.book(mkt, 0.005, L, 3, take="trail", take_m=2.0),
         "v8 fixed profit-take 2x": sb.book(mkt, 0.005, L, 3, take="fixed", take_m=2.0)}
for k, b in books.items():
    a = sc.account(mkt, b)
    try:
        d = ds.deposit_sim(mkt, b, 1)
        dv = f"to Nov 2025 £{d['end']:,.0f} fall {d['worst_fall']:.0%}"
    except Exception as e:
        dv = f"deposit_sim error {e}"
    print(f"{k:30s} to date £{a['value_gbp']:,} | {dv}")
