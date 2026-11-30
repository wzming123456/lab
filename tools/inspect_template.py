"""Workshop 4-1: read-only inspection that prints one line of a daily report.

Read only. This script must not POST anything or change any file except its own output.

Fill in the three TODOs. Rules:
  - Each check prints exactly one row: check | value | level | note
  - level is OK, P2 or P1 (thresholds below).
  - If a value cannot be read, print NOT COLLECTED. Never print 0 for a value you did not read.

Usage:
    python tools/inspect_template.py --url http://127.0.0.1:8080 --log relay.log
"""
import argparse
import json
import urllib.request

THRESHOLDS = {
    "error_lines": {"P2": 1, "P1": 20},       # ERROR lines in the log file
    "gap_ratio": {"P2": 0.05, "P1": 0.20},    # gap events / all events
    "p_slow": {"P2": 0.05, "P1": 0.20},       # share of requests slower than 0.1 s
}


def fetch(url: str, timeout: float = 3.0) -> tuple[int, bytes]:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return resp.status, resp.read()


def check_health(base: str) -> tuple[str, str, str, str]:
    # TODO 1: GET /healthz. 200 -> OK, 503 -> P1, unreachable -> P1 with value NOT COLLECTED.
    raise NotImplementedError


def check_metrics(base: str) -> list[tuple[str, str, str, str]]:
    # TODO 2: GET /metrics and work out gap_ratio and p_slow from
    #   relay_events_total{result="..."} and relay_request_seconds_bucket{le="0.1"} / _count.
    # If /metrics cannot be read, both rows are NOT COLLECTED.
    raise NotImplementedError


def check_log(path: str) -> tuple[str, str, str, str]:
    # TODO 3: count lines whose JSON "level" is "ERROR". Missing file -> NOT COLLECTED.
    raise NotImplementedError


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--log", default="relay.log")
    args = parser.parse_args()
    rows = [check_health(args.url), *check_metrics(args.url), check_log(args.log)]
    print("| check | value | level | note |")
    print("| --- | --- | --- | --- |")
    for row in rows:
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
