"""Account-level simulation: one cash account, the rulebook's sizing and risk limits.

Cash account rules: no borrowing, and money from a sale can only be spent the
next trading day (US T+1 settlement). The balance is held in dollars.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from tradebot.backtest.outcomes import Outcomes, REASONS
from tradebot.config import risk_tier
from tradebot.scoring.engine import Panel


@dataclass
class Costs:
    """IBKR tiered pricing plus an allowance for the bid/ask gap."""
    us_per_share: float = 0.0035
    us_min: float = 0.35
    us_max_pct: float = 0.01
    us_sell_regulatory_pct: float = 0.00003   # SEC fee, roughly
    us_slippage: float = 0.0005               # 0.05% each way on large liquid stocks
    lse_pct: float = 0.0005
    lse_min: float = 1.70                     # USD-priced London lines
    lse_slippage: float = 0.0015
    fx_once: float = 2.0                      # one pound-to-dollar conversion at the start

    def commission(self, value: float, shares: float, lse: bool, sell: bool) -> float:
        if lse:
            return max(self.lse_min, self.lse_pct * value)
        fee = min(max(self.us_min, self.us_per_share * shares), max(self.us_max_pct * value, 0.01))
        return fee + (self.us_sell_regulatory_pct * value if sell else 0.0)

    def slippage(self, lse: bool) -> float:
        return self.lse_slippage if lse else self.us_slippage


@dataclass
class Settings:
    start_gbp: float = 1000.0
    usd_per_gbp: float = 1.27
    start: str = "2015-11-23"
    use_risk_limits: bool = True          # bad week, pause level, stop level
    restart_after_days: int | None = 21   # None = stay off after the stop level trips
    use_weak_market_gate: bool = True
    allow_leveraged: bool = True
    allow_inverse: bool = True
    require_setup: bool = False           # variant: only buy when a dip or breakout is present
    queue_depth: int = 12
    min_trade_usd: float = 40.0
    costs: Costs = field(default_factory=Costs)


@dataclass
class Result:
    equity: pd.Series
    trades: pd.DataFrame
    stop_events: list
    pause_events: list
    skipped: dict


def simulate(panel: Panel, out: Outcomes, rules: dict, st: Settings,
             random_plan: tuple[np.ndarray, np.random.Generator] | None = None) -> Result:
    """Run the account day by day.

    `random_plan` = (number of random candidates to queue each day, rng) replaces
    the score with random picks from the tradeable list; everything else is unchanged.
    """
    dates = panel.close.index
    syms = np.array(panel.close.columns)
    T, N = panel.close.shape
    O = panel.open.to_numpy(float)
    C = panel.close.ffill().to_numpy(float)
    atr = panel.atr.to_numpy(float)
    score = panel.score.to_numpy(float)
    rs = panel.rs_pct.fillna(0).to_numpy(float)
    kind = panel.setup_kind.to_numpy()
    elig = panel.eligible.to_numpy(bool)
    weak = panel.weak_market.to_numpy(bool)
    is_lse = panel.is_lse.to_numpy(bool)
    is_lev = panel.is_leveraged.to_numpy(bool)
    is_inv = panel.is_inverse.to_numpy(bool)
    industry = panel.industry.to_numpy()
    week = dates.isocalendar().week.to_numpy()
    inv_idx = np.where(is_inv)[0]
    if not st.allow_leveraged:
        elig = elig & ~is_lev[None, :]

    r, g, ex, uni = rules["risk"], rules["gates"], rules["exits"], rules["universe"]
    costs = st.costs
    t0 = int(np.searchsorted(dates, pd.Timestamp(st.start)))

    settled = st.start_gbp * st.usd_per_gbp - costs.fx_once
    unsettled = 0.0
    positions: dict[int, dict] = {}
    trades: list[dict] = []
    equity = np.full(T, np.nan)
    eq_prev = settled
    peak = pause_peak = settled
    week_start_eq = settled
    off_until = -1            # stop level: no trading until this day index (T = forever)
    pause_until = -1
    half_until = -1
    waiting_healthy = False
    bad_week = False
    liquidate = False
    queue: list[tuple[int, float]] = []   # (symbol index, size multiplier)
    stop_events, pause_events = [], []
    skipped = {"gap_or_no_price": 0, "cost_check": 0, "no_settled_cash": 0, "industry": 0,
               "leveraged_cap": 0, "too_small": 0}

    def sell(i: int, price: float, t: int, why: str, limit: bool = False):
        nonlocal unsettled
        p = positions.pop(i)
        fill = price * (1 - (0 if limit else costs.slippage(is_lse[i])))
        value = p["shares"] * fill
        fee = costs.commission(value, p["shares"], is_lse[i], sell=True)
        unsettled += value - fee
        pnl = value - fee - p["cost"]
        trades.append({"symbol": syms[i], "entry_date": dates[p["t"]], "exit_date": dates[t],
                       "entry": p["fill"], "exit": fill, "value": p["cost"], "pnl": pnl,
                       "ret": pnl / p["cost"], "reason": why, "score": p["score"],
                       "setup": p["kind"], "days": t - p["t"] + 1, "weak": p["weak"],
                       "fees": fee + p["fee"], "leveraged": bool(is_lev[i] or is_inv[i])})

    for t in range(t0, T):
        settled += unsettled
        unsettled = 0.0
        s = t - 1  # the signal day

        if liquidate:
            for i in list(positions):
                sell(i, O[t, i] if np.isfinite(O[t, i]) else C[s, i], t, "stop_level")
            liquidate = False

        # ---- entries queued last night
        if queue:
            tier = risk_tier(rules, eq_prev / st.usd_per_gbp)
            new_today = 0
            for i, mult in queue:
                if len(positions) >= tier["max_positions"] or new_today >= tier["max_new_per_day"]:
                    break
                if i in positions:
                    continue
                if not out.valid[s, i]:
                    skipped["gap_or_no_price"] += 1
                    continue
                if sum(industry[j] == industry[i] for j in positions) >= rules["rules"]["max_positions_per_industry"]:
                    skipped["industry"] += 1
                    continue
                price = out.entry[s, i] * (1 + costs.slippage(is_lse[i]))
                stop_dist = ex["stop_atr"] * atr[s, i]
                value = min(r["risk_per_trade_pct"] / 100 * eq_prev / stop_dist * price,
                            eq_prev / tier["max_positions"]) * mult
                if is_lev[i] or is_inv[i]:
                    held = sum(p["shares"] * C[s, j] for j, p in positions.items() if is_lev[j] or is_inv[j])
                    room = uni["leveraged"]["max_account_pct"] / 100 * eq_prev - held
                    if room < st.min_trade_usd:
                        skipped["leveraged_cap"] += 1
                        continue
                    value = min(value, room)
                fee_guess = costs.commission(value, value / price, is_lse[i], sell=False)
                if value + fee_guess > settled:
                    value = settled - fee_guess - 0.01
                    if value < st.min_trade_usd:
                        skipped["no_settled_cash"] += 1
                        continue
                if value < st.min_trade_usd:
                    skipped["too_small"] += 1
                    continue
                shares = value / price   # fractional shares
                fee = costs.commission(value, shares, is_lse[i], sell=False)
                round_trip = 2 * fee + 2 * costs.slippage(is_lse[i]) * value
                target_gain = ex["target_atr"] * atr[s, i] / price * value
                if target_gain < g["cost_check_min_multiple"] * round_trip:
                    skipped["cost_check"] += 1
                    continue
                settled -= value + fee
                positions[i] = {"shares": shares, "fill": price, "cost": value + fee, "fee": fee, "t": t,
                                "exit_day": int(out.exit_day[s, i]), "exit_price": float(out.exit_price[s, i]),
                                "reason": REASONS[out.reason[s, i]], "limit": bool(out.limit_exit[s, i]),
                                "score": score[s, i], "kind": int(kind[s, i]), "weak": bool(weak[s])}
                new_today += 1
            queue = []

        # ---- exits due today
        for i in [i for i, p in positions.items() if p["exit_day"] <= t]:
            p = positions[i]
            sell(i, p["exit_price"], t, p["reason"], p["limit"])

        # ---- end of day: value the account and apply the risk limits
        eq = settled + unsettled + sum(p["shares"] * C[t, i] for i, p in positions.items())
        equity[t] = eq
        eq_prev = eq
        if t == T - 1:
            break
        new_week = week[t + 1] != week[t]
        if new_week:
            week_start_eq, bad_week = eq, False
        peak, pause_peak = max(peak, eq), max(pause_peak, eq)

        if st.use_risk_limits:
            if off_until >= 0 and t >= off_until:
                off_until, peak, pause_peak = -1, eq, eq
            if off_until < 0 and eq <= peak * (1 - r["stop_drawdown_pct"] / 100):
                stop_events.append(dates[t])
                liquidate = True
                off_until = T if st.restart_after_days is None else t + st.restart_after_days
            elif off_until < 0 and t > pause_until and eq <= pause_peak * (1 - r["pause_drawdown_pct"] / 100):
                pause_events.append(dates[t])
                pause_until, pause_peak, waiting_healthy = t + r["pause_days"], eq, True
            if not new_week and eq <= week_start_eq * (1 - r["bad_week_loss_pct"] / 100):
                bad_week = True
            if waiting_healthy and t >= pause_until and not weak[t]:
                waiting_healthy, half_until = False, t + 5 * r["resume_half_size_weeks"]
            blocked = off_until >= 0 or t < pause_until or waiting_healthy or bad_week
        else:
            blocked = False
        if blocked:
            continue

        # ---- tonight's shortlist for tomorrow's open
        is_weak = bool(weak[t]) and st.use_weak_market_gate and g["weak_market"] is not None
        mult = (g["weak_market"]["size_multiplier"] if is_weak else 1.0) * (0.5 if t < half_until else 1.0)
        if random_plan is not None:
            counts, rng = random_plan
            if counts[t] > 0:
                pool = np.where(elig[t])[0]
                picks = rng.choice(pool, size=min(len(pool), counts[t] + 3), replace=False)
                queue = [(int(i), mult * (uni["leveraged"]["size_multiplier"] if is_lev[i] else 1.0)) for i in picks]
            continue
        threshold = g["weak_market"]["score_threshold"] if is_weak else uni["us_core"]["score_threshold"]
        ok = elig[t] & (score[t] >= threshold)
        if st.require_setup:
            ok &= kind[t] > 0
        idx = np.where(ok)[0]
        idx = idx[np.lexsort((-rs[t, idx], -score[t, idx]))][: st.queue_depth]
        queue = [(int(i), mult * (uni["leveraged"]["size_multiplier"] if is_lev[i] else 1.0)) for i in idx]
        inv = uni["inverse"]
        if (st.allow_inverse and weak[t] and len(inv_idx)
                and len(positions) >= inv["only_when_weak_market_and_min_positions"]
                and not any(is_inv[j] for j in positions)):
            queue.insert(0, (int(inv_idx[0]), mult * inv["size_multiplier"]))

    for i in list(positions):   # anything still open at the end is valued at the last close
        sell(i, C[T - 1, i], T - 1, "end_of_data")
    eq_series = pd.Series(equity, index=dates).iloc[t0:]
    return Result(eq_series, pd.DataFrame(trades), stop_events, pause_events, skipped)
