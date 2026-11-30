"""Send events from a JSONL file to relay, one request per line.

    export RELAY_API_KEY=...            # the raw key comes from the environment, never argv
    python tools/send_events.py data/events_day1.jsonl
    python tools/send_events.py data/events_day1.jsonl --dry-run  # 试运行，不发请求

Retries connection errors and 5xx with backoff. 4xx is not retried: the request itself is wrong.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

URL = os.environ.get("RELAY_URL", "http://127.0.0.1:8080")
TIMEOUT = 5
RETRIES = 3


def post(event: dict, key: str, dry_run: bool = False) -> tuple[int, dict]:
    data = json.dumps(event).encode("utf-8")
    headers = {"Content-Type": "application/json", "X-Api-Key": key}
    
    # 如果是 dry-run 模式，只打印信息并返回，绝不发起请求
    if dry_run:
        safe_headers = headers.copy()
        safe_headers["X-Api-Key"] = "***"  # 脱敏，防止密钥泄露
        print(f"[DRY-RUN] POST {URL}/events")
        print(f"[DRY-RUN] Headers: {safe_headers}")
        print(f"[DRY-RUN] Body: {json.dumps(event)}")
        return 200, {"status": "dry-run success"}

    req = urllib.request.Request(
        URL + "/events", data=data, method="POST", headers=headers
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
    parser = argparse.ArgumentParser(description="Send events from a JSONL file to relay.")
    parser.add_argument("file", help="Path to the JSONL file")
    parser.add_argument("--dry-run", action="store_true", help="Print events without sending requests")
    args = parser.parse_args()

    key = os.environ.get("RELAY_API_KEY")
    if not key:
        sys.exit("set RELAY_API_KEY first")

    with open(args.file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            ev = json.loads(line)
            
            # 将 dry_run 标志传给 post 函数
            code, body = post(ev, key, dry_run=args.dry_run)
            print(f"{ev.get('source')} seq={ev.get('seq')} id={ev.get('event_id')} -> {code} {json.dumps(body)}")


if __name__ == "__main__":
    main()