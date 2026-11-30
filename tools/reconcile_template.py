"""Workshop 3-3: reconcile our event feed against the external stock count.

Inputs
  data/events_day1.jsonl     the raw feed as received. It contains resends and a gap.
  data/warehouse_count.csv   the external count. It is the source of truth.

Output: one row per SKU
  sku | ours | external | diff | verdict

Rules
  - A resend of the same event_id is counted once.
  - If a SKU is missing on one side, print NOT COLLECTED for that side. Do not treat it as 0.
  - verdict is MATCH or MISMATCH. Do not "explain" a mismatch in code; list the event_ids
    that touched that SKU so a person can look.
"""
import csv
import json
import sys


def load_events(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip() and not line.startswith("#")]


def load_counts(path: str) -> dict[str, int]:
    with open(path, encoding="utf-8") as f:
        return {row["sku"]: int(row["count"]) for row in csv.DictReader(f)}


def our_totals(events: list[dict]) -> dict[str, int]:
    # TODO: deduplicate by event_id, then sum delta per sku.
    raise NotImplementedError


def main() -> None:
    events = load_events(sys.argv[1] if len(sys.argv) > 1 else "data/events_day1.jsonl")
    counts = load_counts(sys.argv[2] if len(sys.argv) > 2 else "data/warehouse_count.csv")
    ours = our_totals(events)
    # TODO: print the table described above, sorted by sku.
    raise NotImplementedError


if __name__ == "__main__":
    main()
