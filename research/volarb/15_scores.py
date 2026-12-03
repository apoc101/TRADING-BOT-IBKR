"""Build and test several intraday volatility scoring systems.
Fitted on 2016-2020 only (2020 used to decide when the pattern-learner stops), tested untouched on 2021 to July 2025.
Usage: python 15_scores.py <score_table.npz> [preds_out.npz]"""
import sys, numpy as np, pandas as pd, lightgbm as lgb
Z = np.load(sys.argv[1]); X, Y, day, stock, tix = Z["X"], Z["Y"], Z["day"], Z["stock"], Z["tix"]; names = list(Z["names"]); dates = Z["dates"]; times = list(Z["times"])
dt = dates[day]; f = {n: X[:, i] for i, n in enumerate(names)}
good = np.isfinite(Y).all(1) & (dt >= 20160601)
train, valid, test = good & (dt < 20200101), good & (dt >= 20200101) & (dt < 20210101), good & (dt >= 20210101)
fit = train | valid
HOR = ["to next mark", "to the close", "to next day's close"]; COST = 0.002
Xc = np.nan_to_num(np.clip(X, -10, 10), nan=0.0)
# ---- A: points scores (hand-built from volatility logic) ----
def bounce_points():
    s = np.zeros(len(X))
    s += 25 * (f["move_sd"] <= -2) + 10 * (f["move_sd"] <= -3)
    s += 20 * (f["vs_peers_sd"] <= -1.5)
    s += 15 * ((f["earn_now"] == 0) & (f["earn_recent"] == 0) & (f["earn_due"] == 0))
    s += 10 * (f["range_spike"] >= 2)
    s += 10 * ((f["vix_term"] > 1) | (f["vix"] >= 25))
    s += 5 * (f["vol_rank"] >= 0.66) + 5 * (f["pos_in_range"] >= 0.3)
    return s
def momentum_points():
    s = np.zeros(len(X))
    s += 25 * (f["move_sd"] >= 2) + 10 * (f["move_sd"] >= 3)
    s += 20 * (f["vs_peers_sd"] >= 1.5)
    s += 15 * (f["earn_now"] == 1)
    s += 10 * (f["vs_vwap_sd"] > 0) + 10 * (f["range_spike"] >= 2)
    s += 5 * (f["pos_in_range"] >= 0.8) + 5 * (f["from_open_sd"] > 0)
    return s
scores = {("points: bounce", h): bounce_points() for h in range(3)}
scores.update({("points: momentum", h): momentum_points() for h in range(3)})
# ---- B: weighted score (ridge regression on the measures plus a few pairings) ----
inter = np.column_stack([Xc, Xc[:, names.index("move_sd")] * Xc[:, names.index("vix")] / 20, Xc[:, names.index("move_sd")] * Xc[:, names.index("earn_now")],
                         Xc[:, names.index("vs_peers_sd")] * Xc[:, names.index("vix_term")], Xc[:, names.index("move_sd")] * Xc[:, names.index("range_spike")],
                         np.abs(Xc[:, names.index("move_sd")]), Xc[:, names.index("move_sd")] * Xc[:, names.index("time")]])
mu, sg = inter[fit].mean(0), inter[fit].std(0) + 1e-9; Zs = ((inter - mu) / sg).astype(np.float32)
for hI in range(3):
    y = np.clip(Y[fit, hI], -0.1, 0.1); A = Zs[fit]
    w = np.linalg.solve(A.T @ A + 1000 * np.eye(A.shape[1]), A.T @ (y - y.mean()))
    scores[("weighted", hI)] = Zs @ w
    if hI == 1: wts = pd.Series(w[:len(names)] * 1e4, index=names).round(2)
# ---- C: pattern-learning score (gradient-boosted trees) ----
imp = {}
for hI in range(3):
    ds = lgb.Dataset(X[train], np.clip(Y[train, hI], -0.1, 0.1), feature_name=names); dv_ = lgb.Dataset(X[valid], np.clip(Y[valid, hI], -0.1, 0.1))
    mdl = lgb.train(dict(objective="huber", alpha=0.02, learning_rate=0.03, num_leaves=31, min_data_in_leaf=3000, feature_fraction=0.7, bagging_fraction=0.5, bagging_freq=1,
                         lambda_l2=10, verbose=-1, num_threads=4), ds, 600, valid_sets=[dv_], callbacks=[lgb.early_stopping(40, verbose=False)])
    scores[("pattern-learning", hI)] = mdl.predict(X, num_iteration=mdl.best_iteration)
    imp[HOR[hI]] = pd.Series(mdl.feature_importance("gain"), index=names); print("trees used", HOR[hI], mdl.best_iteration, flush=True)
# ---- evaluate ----
key = day.astype(np.int64) * 10 + tix                     # one group per day and time of day
def evaluate(s, hI, mask, label):
    y = Y[:, hI]; out = []
    df = pd.DataFrame({"s": s[mask], "y": y[mask], "day": day[mask], "key": key[mask]})
    df["mkt"] = df.groupby("key").y.transform("mean")
    ndays = df.day.nunique()
    for nm, sel in (("top 1% of scores", df.s >= df.s.quantile(.99)), ("top 0.1%", df.s >= df.s.quantile(.999)),
                    ("best 3 at each time of day", df.groupby("key").s.rank(ascending=False, method="first") <= 3),
                    ("best 3 of the whole day", df.groupby("day").s.rank(ascending=False, method="first") <= 3)):
        g = df[sel]; bd = (g.y - COST).groupby(g.day).mean(); be = (g.y - g.mkt).groupby(g.day).mean()
        out.append(dict(period=label, pick=nm, trades_per_day=round(len(g) / ndays, 1), before_fees=round(g.y.mean() * 100, 3), after_fees=round((g.y.mean() - COST) * 100, 3),
                        dayavg_after_fees=round(bd.mean() * 100, 3), edge_vs_random=round((g.y - g.mkt).mean() * 100, 3), t_edge=round(be.mean() / be.std() * len(be) ** .5, 1),
                        win=round((g.y > COST).mean() * 100)))
    return out
rows = []
for (sys_, hI), s in scores.items():
    for mask, lab in ((fit, "2016-20 (fitted)"), (test, "2021-25 (untouched)")):
        for r in evaluate(s, hI, mask, lab): rows.append(dict(system=sys_, horizon=HOR[hI], **r))
res = pd.DataFrame(rows); res.to_csv("out_scores.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 500)
print(res[res.period.str.startswith("2021")].drop(columns="period").to_string(index=False))
print("\nweights in the weighted score (to the close; + means a higher value predicts a rise):\n", wts.sort_values().to_string())
print("\nwhat the pattern-learner leans on (share of gain):\n", (pd.DataFrame(imp) / pd.DataFrame(imp).sum() * 100).round(1).sort_values("to the close", ascending=False).to_string())
if len(sys.argv) > 2:
    np.savez(sys.argv[2], **{f"{a}|{h}": s.astype(np.float32) for (a, h), s in scores.items()}, test=test, fit=fit)
