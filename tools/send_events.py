"""Send events from a JSONL file to relay, one request per line.

    export RELAY_API_KEY=...            # the raw key comes from the environment, never argv
    python tools/send_events.py data/events_day1.jsonl

Retries connection errors and 5xx with backoff. 4xx is not retried: the request itself is wrong.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

URL = os.environ.get("RELAY_URL", "http://127.0.0.1:8080")
TIMEOUT = 5
RETRIES = 3


def post(event: dict, key: str) -> tuple[int, dict]:
    data = json.dumps(event).encode("utf-8")
    req = urllib.request.Request(
        URL + "/events", data=data, method="POST",
        headers={"Content-Type": "application/json", "X-Api-Key": key},
    )
    delay = 0.5
    for attempt in range(1, RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.status, json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as err:
            body = json.loads(err.read() or b"{}")
            if err.code < 500 and err.code != 429:
                return err.code, body
            wait = float(err.headers.get("Retry-After", delay)) if err.code == 429 else delay
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == RETRIES:
                return 0, {"error": f"connection failed: {err}"}
            wait = delay
        time.sleep(wait)
        delay *= 2
    return 0, {"error": "gave up after retries"}


def main() -> None:
    key = os.environ.get("RELAY_API_KEY")
    if not key:
        sys.exit("set RELAY_API_KEY first")
    if len(sys.argv) != 2:
        sys.exit("usage: python tools/send_events.py <events.jsonl>")
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            ev = json.loads(line)
            code, body = post(ev, key)
            print(f"{ev.get('source')} seq={ev.get('seq')} id={ev.get('event_id')} -> {code} {json.dumps(body)}")


if __name__ == "__main__":
    main()
