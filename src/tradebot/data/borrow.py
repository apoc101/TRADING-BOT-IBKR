"""Daily borrow snapshot: which US stocks Alpaca lets you short, and which are easy to borrow.

Why: most of the project's strongest near misses are shorts of small, stretched stocks, and nothing records
whether those names could actually have been borrowed on the day. One request to Alpaca's asset list gives
the whole market's shortable / easy-to-borrow flags; saved daily, it becomes a borrow history that the
research loop, the movers lab and the reviewer can join on (date, symbol). Record-only: nothing trades on it.

    python -m tradebot.data.borrow --state paper-log      # writes paper-log/borrow/<NY date>.csv.gz

Alpaca's flags are a proxy for a broker's borrow (IBKR's own availability can differ), and they are a
snapshot at the time of the run (after the close), not intraday.
"""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

NY = ZoneInfo("America/New_York")
COLS = ["symbol", "exchange", "shortable", "easy_to_borrow", "marginable", "fractionable"]


def snapshot(assets: list[dict]) -> pd.DataFrame:
    rows = [{k: a.get(k) for k in COLS} for a in assets
            if a.get("tradable") and a.get("exchange") not in ("OTC", "CRYPTO")]
    df = pd.DataFrame(rows, columns=COLS)
    for k in COLS[2:]:
        df[k] = df[k].fillna(False).astype(bool).astype(int)
    return df.sort_values("symbol").reset_index(drop=True)


def save(state: Path, df: pd.DataFrame, day: str | None = None) -> Path:
    day = day or datetime.now(NY).date().isoformat()
    out = Path(state) / "borrow" / f"{day}.csv.gz"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, compression="gzip")
    return out


def load(state: Path, day: str) -> pd.DataFrame | None:
    """Snapshot for a day, or the latest one before it (weekends, holidays, a missed run)."""
    files = sorted(p for p in (Path(state) / "borrow").glob("*.csv.gz") if p.name[:10] <= day)
    return pd.read_csv(files[-1]) if files else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="paper-log")
    a = ap.parse_args()
    from tradebot.paper.alpaca import Alpaca
    df = snapshot(Alpaca().assets())
    out = save(Path(a.state), df)
    print(f"borrow: {len(df)} tradable stocks, {int(df.shortable.sum())} shortable, "
          f"{int(df.easy_to_borrow.sum())} easy to borrow -> {out}")


if __name__ == "__main__":
    main()
