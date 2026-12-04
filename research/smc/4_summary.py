"""Headline tables for the report. Usage: python 4_summary.py <work_dir> <out_dir>"""
import sys, json, numpy as np, pandas as pd
import engine as G
WORK, OUT = sys.argv[1:3]
P = ["2018-21", "2022-24", "2025-26"]; WEEKS = {"2018-21": 208.7, "2022-24": 156.4, "2025-26": 99.0}
S = {}
b = pd.read_csv(f"{OUT}/outcome_book.csv")
S["book"] = {g: [dict(event=e, **{f"{k}_{p}": (None if x.empty else float(x[k].iloc[0])) for p in P for k in ("n", "bp_+1h", "t_+1h", "bp_close", "t_close")
                              for x in [b[(b.group == g) & (b.side == "both") & (b.event == e) & (b.period == p)]]}) for e in G.EVENTS] for g in ("stock", "index")}
T = pd.read_parquet(f"{WORK}/trades_all.parquet", columns=["index", "chain", "period", "sp", "g1", "n1", "r1", "rn1", "w1", "week", "hold", "level", "dispb", "bias", "disc", "sess", "date"])
T["R"] = T.g1 / T.sp; T["rR"] = T.r1 / T.sp; T["Rf"] = (T.g1 - 0.00015) / T.sp
def chain_rows(x, fut):
    rows = []
    for (ch, p), d in x.groupby(["chain", "period"]):
        wm = d.groupby("week").n1.mean()
        r = dict(chain=G.CHAINS[int(ch)], period=p, n=len(d), per_week=len(d) / WEEKS[p], hit2R=float((d.w1 == 1).mean()), stop=float(100 * d.sp.median()),
                 hold_min=float(5 * d.hold.mean()), gross=float(100 * d.g1.mean()), rnd_gross=float(100 * d.r1.mean()), net=float(100 * d.n1.mean()),
                 rnd_net=float(100 * d.rn1.mean()), R=float(d.R.mean()), rnd_R=float(d.rR.mean()), t_net=float(wm.mean() / (wm.std() / np.sqrt(len(wm)))))
        if fut: r["R_fut"] = float(d.Rf.mean()); r["t_fut"] = float(d.Rf.mean() / (d.Rf.std() / np.sqrt(len(d))))
        rows.append(r)
    return rows
S["chains_stock"] = chain_rows(T[~T["index"]], False); S["chains_index"] = chain_rows(T[T["index"]], True)
m = (~T["index"]) & (T.chain == 2) & (T.level < 3) & (T.dispb == 1) & (T.bias == 1) & (T.disc == 1) & (T.sess == 0)
S["six"] = chain_rows(T[m], False)
m = (~T["index"]) & (T.chain == 7) & (T.level < 3) & (T.dispb == 1) & (T.bias == 1) & (T.disc == 1) & (T.sess == 0)
S["six_tight"] = chain_rows(T[m], False)
V = pd.read_csv(f"{OUT}/variants_stocks.csv"); d = V[V["n_2022-24"] >= 300]
c = ["chain", "level", "side", "session", "bias", "zone", "displacement", "stop", "target"]
top = d.sort_values("net_2022-24", ascending=False)
S["variants"] = dict(total=len(V), enough=len(d), passed=int((d["net_2022-24"] >= 0.5).sum()), positive=int((d["net_2022-24"] > 0).sum()),
                     rnd_positive=int((d["rnd_net_2022-24"] > 0).sum()), best_rnd=float(d["rnd_net_2022-24"].max()),
                     mean_net=float(d["net_2022-24"].mean()), mean_rnd=float(d["rnd_net_2022-24"].mean()), mean_gross=float(d["gross_2022-24"].mean()),
                     top50_design=float(top.head(50)["net_2022-24"].mean()), top50_hold=float(top.head(50)["net_2025-26"].mean()),
                     top50_gross_design=float(top.head(50)["gross_2022-24"].mean()), top50_gross_hold=float(top.head(50)["gross_2025-26"].mean()),
                     corr=float(d[["gross_2022-24", "gross_2025-26"]].corr().iloc[0, 1]),
                     top=json.loads(top.head(8)[c + ["n_2022-24", "net_2022-24", "gross_2022-24", "rnd_net_2022-24", "n_2025-26", "net_2025-26", "gross_2025-26", "net_2018-21"]].to_json(orient="records")))
bins = np.arange(-0.65, 0.2001, 0.025)
S["hist"] = dict(bins=bins.round(3).tolist(), real=np.histogram(d["net_2022-24"], bins)[0].tolist(), rnd=np.histogram(d["rnd_net_2022-24"], bins)[0].tolist(),
                 hold=np.histogram(d["net_2025-26"].dropna().clip(-0.65, 0.2), bins)[0].tolist())
Vi = pd.read_csv(f"{OUT}/variants_index.csv"); di = Vi[Vi["n_2022-24"] >= 100]; ti = di.sort_values("R_2022-24", ascending=False).head(20)
S["index_variants"] = dict(enough=len(di), mean_R=float(di["R_2022-24"].mean()), mean_rnd_R=float(di["rnd_R_2022-24"].mean()), max_win=float(di["win_2022-24"].max()),
                           top20_design=float(ti["R_2022-24"].mean()), top20_hold=float(ti["R_2025-26"].mean()), top20_early=float(ti["R_2018-21"].mean()))
S["counts"] = dict(trades=int(len(T)), stocks=int((~T["index"]).sum()))
json.dump(S, open(f"{OUT}/summary.json", "w"), indent=1)
print(json.dumps({k: S[k] for k in ("variants", "six", "six_tight", "index_variants", "counts")}, indent=1)[:6000])
for k in ("chains_stock", "chains_index"): print(pd.DataFrame(S[k]).round(3).to_string())
