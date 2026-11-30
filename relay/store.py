import sqlite3
import threading

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    event_id    TEXT PRIMARY KEY,
    source      TEXT NOT NULL,
    seq         INTEGER NOT NULL,
    sku         TEXT NOT NULL,
    delta       INTEGER NOT NULL,
    ts          TEXT NOT NULL,
    received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sources (
    source   TEXT PRIMARY KEY,
    next_seq INTEGER NOT NULL
);
"""


class Store:
    """Stores stock movement events. Each source sends seq 1, 2, 3, ... in order."""

    def __init__(self, path: str) -> None:
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._conn:
            self._conn.executescript(SCHEMA)

    def ping(self) -> bool:
        with self._lock:
            return self._conn.execute("SELECT 1").fetchone() == (1,)

    def accept(self, ev: dict, received_at: str) -> tuple[str, int]:
        """Return (result, next_expected_seq).

        result is one of:
          accepted  - stored; the source's next expected seq moves forward
          duplicate - seq already seen, or event_id already stored; nothing new is stored
          gap       - seq is ahead of what we expect; the sender must resend the missing ones
        """
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT next_seq FROM sources WHERE source = ?", (ev["source"],)
            ).fetchone()
            expected = row[0] if row else 1
            if ev["seq"] < expected:
                return "duplicate", expected
            if ev["seq"] > expected:
                return "gap", expected
            try:
                self._conn.execute(
                    "INSERT INTO events (event_id, source, seq, sku, delta, ts, received_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (ev["event_id"], ev["source"], ev["seq"], ev["sku"], ev["delta"], ev["ts"], received_at),
                )
                result = "accepted"
            except sqlite3.IntegrityError:
                # Same event_id under a new seq: the seq is used up, the movement is not counted twice.
                result = "duplicate"
            self._conn.execute(
                "INSERT INTO sources (source, next_seq) VALUES (?, ?) "
                "ON CONFLICT(source) DO UPDATE SET next_seq = excluded.next_seq",
                (ev["source"], expected + 1),
            )
            return result, expected + 1

    def totals(self) -> dict[str, int]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT sku, SUM(delta) FROM events GROUP BY sku ORDER BY sku"
            ).fetchall()
        return {sku: int(total) for sku, total in rows}

    def close(self) -> None:
        self._conn.close()
