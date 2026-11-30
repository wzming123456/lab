import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    port: int
    db_path: str
    keys_file: str
    version: str
    log_file: str
    host: str


def load_config(env=None) -> Config:
    env = os.environ if env is None else env
    return Config(
        port=int(env.get("RELAY_PORT", "8080")),
        db_path=env.get("RELAY_DB", "relay.db"),
        keys_file=env.get("RELAY_KEYS_FILE", "data/keys.json"),
        version=env.get("RELAY_VERSION", "1.2.0"),
        log_file=env.get("RELAY_LOG_FILE", ""),
        host=env.get("RELAY_HOST", "127.0.0.1"),
    )
