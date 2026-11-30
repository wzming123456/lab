import json
import sys
import threading
from datetime import datetime, timezone

_lock = threading.Lock()
_stream = sys.stderr


def set_output(path: str) -> None:
    global _stream
    if path:
        _stream = open(path, "a", encoding="utf-8", buffering=1)


def mask(value: str | None) -> str:
    """Show only the last 4 characters of a secret."""
    if not value:
        return ""
    return "****" + value[-4:]


def log(level: str, msg: str, **fields) -> None:
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "level": level,
        "msg": msg,
    }
    record.update(fields)
    line = json.dumps(record, ensure_ascii=False)
    with _lock:
        _stream.write(line + "\n")
        _stream.flush()
