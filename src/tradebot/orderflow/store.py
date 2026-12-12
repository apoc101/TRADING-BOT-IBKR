"""Daily parquet store for the order-flow recorder.

Rows are buffered in memory per stream and written every ``flush_seconds`` as small part files:

    <root>/<YYYY-MM-DD>/<stream>/part-<n>.parquet

After the session, :func:`compact` joins each stream's parts into one zstd-compressed file
``<root>/<YYYY-MM-DD>/<stream>.parquet`` and removes the parts. A crash loses at most one flush interval.
All timestamps are int64 nanoseconds since the epoch, UTC. The day is the New York trading date.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

STREAMS: dict[str, list[tuple[str, str]]] = {
    # Level 1, one row per ticker update batch (IBKR aggregates stock quotes about every 250 ms)
    "l1": [("ts", "int64"), ("symbol", "string"), ("bid", "float64"), ("bid_size", "float64"),
           ("ask", "float64"), ("ask_size", "float64"), ("last", "float64"), ("last_size", "float64"),
           ("volume", "float64"), ("high", "float64"), ("low", "float64"), ("prev_close", "float64"),
           ("halted", "float64"), ("shortable_shares", "float64"), ("mdt", "int8")],
    # Tick-by-tick trades ("AllLast"): ts is the exchange time, recv_ts when the recorder got it
    "trades": [("ts", "int64"), ("recv_ts", "int64"), ("symbol", "string"), ("price", "float64"),
               ("size", "float64"), ("exchange", "string"), ("conditions", "string"),
               ("past_limit", "bool"), ("unreported", "bool")],
    # Tick-by-tick top-of-book changes ("BidAsk")
    "quotes": [("ts", "int64"), ("recv_ts", "int64"), ("symbol", "string"), ("bid", "float64"),
               ("ask", "float64"), ("bid_size", "float64"), ("ask_size", "float64")],
    # Level 2 book changes: op 0 insert, 1 update, 2 delete; side 0 ask, 1 bid
    "depth": [("ts", "int64"), ("symbol", "string"), ("position", "int16"), ("mm", "string"),
              ("op", "int8"), ("side", "int8"), ("price", "float64"), ("size", "float64")],
    # Everything else: watchlist changes, hot set changes, halts, crawler signal ids, connection events
    "events": [("ts", "int64"), ("symbol", "string"), ("kind", "string"), ("ref", "string"), ("detail", "string")],
}


def _schema(stream: str):
    import pyarrow as pa
    types = {"int64": pa.int64(), "int16": pa.int16(), "int8": pa.int8(), "float64": pa.float64(),
             "string": pa.string(), "bool": pa.bool_()}
    return pa.schema([(n, types[t]) for n, t in STREAMS[stream]])


class Store:
    """Buffers rows per stream and writes part files. Thread-safe enough for one writer + one flusher."""

    def __init__(self, root: Path | str, day: str):
        self.root = Path(root)
        self.day = day
        self.buf: dict[str, list[tuple]] = {s: [] for s in STREAMS}
        self.counts: dict[str, int] = {s: 0 for s in STREAMS}
        self._lock = threading.Lock()
        self._seq = self._next_seq()

    @property
    def day_dir(self) -> Path:
        return self.root / self.day

    def _next_seq(self) -> int:
        n = 0
        for s in STREAMS:
            for f in (self.day_dir / s).glob("part-*.parquet"):
                try:
                    n = max(n, int(f.stem.split("-")[1]) + 1)
                except (IndexError, ValueError):
                    pass
        return n

    def add(self, stream: str, row: tuple) -> None:
        if len(row) != len(STREAMS[stream]):
            raise ValueError(f"{stream}: expected {len(STREAMS[stream])} fields, got {len(row)}")
        with self._lock:
            self.buf[stream].append(row)

    def event(self, ts: int, symbol: str | None, kind: str, ref: str | None = None, detail=None) -> None:
        d = detail if detail is None or isinstance(detail, str) else json.dumps(detail, separators=(",", ":"), default=str)
        self.add("events", (int(ts), symbol, kind, ref, d))

    def pending(self) -> int:
        return sum(len(v) for v in self.buf.values())

    def flush(self) -> dict[str, int]:
        """Write every non-empty buffer to a new part file. Returns rows written per stream."""
        import pyarrow as pa
        import pyarrow.parquet as pq
        with self._lock:
            taken = {s: rows for s, rows in self.buf.items() if rows}
            self.buf = {s: [] for s in STREAMS}
            seq = self._seq
            self._seq += 1
        out = {}
        for s, rows in taken.items():
            schema = _schema(s)
            cols = list(zip(*rows))
            table = pa.table({f.name: pa.array(list(c), type=f.type) for f, c in zip(schema, cols)}, schema=schema)
            d = self.day_dir / s
            d.mkdir(parents=True, exist_ok=True)
            tmp = d / f".part-{seq:06d}.tmp"
            pq.write_table(table, tmp, compression="zstd")
            tmp.rename(d / f"part-{seq:06d}.parquet")
            self.counts[s] += len(rows)
            out[s] = len(rows)
        return out


def compact(day_dir: Path | str) -> dict[str, int]:
    """Join each stream's part files into <stream>.parquet (zstd, sorted by ts). Safe to run twice.

    An existing compacted file is merged with any parts written after it (a restart after compaction).
    Returns rows per stream in the final files.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq
    day_dir = Path(day_dir)
    out = {}
    for s in STREAMS:
        parts = sorted((day_dir / s).glob("part-*.parquet")) if (day_dir / s).exists() else []
        final = day_dir / f"{s}.parquet"
        if not parts:
            if final.exists():
                out[s] = pq.read_metadata(final).num_rows
            continue
        tables = [pq.read_table(final)] if final.exists() else []
        tables += [pq.read_table(p) for p in parts]
        t = pa.concat_tables(tables, promote_options="default").sort_by("ts")
        tmp = day_dir / f".{s}.parquet.tmp"
        pq.write_table(t, tmp, compression="zstd", compression_level=9, row_group_size=500_000)
        tmp.rename(final)
        for p in parts:
            p.unlink()
        try:
            (day_dir / s).rmdir()
        except OSError:
            pass
        out[s] = t.num_rows
    return out
