"""Print the sha256 of an API key for data/keys.json.

The key is read without echo, so it does not land in shell history or `ps` output:
    python tools/hash_key.py
"""
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from relay.auth import hash_key  # noqa: E402

if __name__ == "__main__":
    raw = getpass.getpass("API key: ") if sys.stdin.isatty() else sys.stdin.readline().strip()
    if not raw:
        sys.exit("empty key")
    print(hash_key(raw))
