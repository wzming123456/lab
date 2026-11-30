import hashlib
import json


def hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def load_keys(path: str) -> dict[str, str]:
    """Return {client_name: sha256_hex}. The keys file never holds raw keys."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    keys: dict[str, str] = {}
    for item in data["clients"]:
        name = item["name"]
        digest = item["sha256"].lower()
        if len(digest) != 64:
            raise ValueError(f"bad sha256 for client {name}")
        keys[name] = digest
    return keys


def verify(presented: str | None, keys: dict[str, str]) -> str | None:
    """Return the client name for a presented raw key, or None.

    Workshop 3-1 (Day 3). Requirements:
      1. An empty or missing key returns None.
      2. Hash the presented key with hash_key(); never compare raw keys.
      3. Compare digests with hmac.compare_digest, not ==.
      4. Do not log or print the presented key.
    tests/test_auth.py describes the expected behaviour.
    """
    raise NotImplementedError("Workshop 3-1: implement verify()")
