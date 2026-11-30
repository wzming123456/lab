import json
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import auth
from .config import Config, load_config
from .logs import log, mask, set_output
from .metrics import Metrics
from .store import Store

MAX_BODY = 64 * 1024
REQUIRED = {"event_id": str, "source": str, "seq": int, "sku": str, "delta": int, "ts": str}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def validate_event(ev) -> str | None:
    """Return an error message, or None when the event is valid."""
    if not isinstance(ev, dict):
        return "body must be a JSON object"
    for field, kind in REQUIRED.items():
        if field not in ev:
            return f"missing field: {field}"
        if not isinstance(ev[field], kind) or isinstance(ev[field], bool):
            return f"wrong type for field: {field}"
    if ev["seq"] < 1:
        return "seq must be >= 1"
    if not ev["ts"].endswith("Z"):
        return "ts must be UTC and end with Z"
    try:
        datetime.fromisoformat(ev["ts"].replace("Z", "+00:00"))
    except ValueError:
        return "ts is not ISO 8601"
    return None


class App:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.metrics = Metrics()
        self.store = Store(config.db_path)
        self.keys: dict[str, str] = {}
        try:
            self.keys = auth.load_keys(config.keys_file)
            log("INFO", "keys loaded", clients=len(self.keys))
        except (OSError, ValueError, KeyError) as exc:
            log("ERROR", "keys not loaded", error=type(exc).__name__, keys_file=config.keys_file)

    def authenticate(self, presented: str | None) -> str | None:
        return auth.verify(presented, self.keys)

    def health(self) -> tuple[int, dict]:
        db_ok = False
        try:
            db_ok = self.store.ping()
        except Exception:  # noqa: BLE001 - health must answer, not crash
            db_ok = False
        keys_ok = len(self.keys) > 0
        ok = db_ok and keys_ok
        body = {
            "status": "ok" if ok else "degraded",
            "version": self.config.version,
            "checks": {"db": db_ok, "keys_loaded": len(self.keys)},
        }
        return (200 if ok else 503), body


def make_handler(app: App):
    class Handler(BaseHTTPRequestHandler):
        server_version = "relay"

        def log_message(self, fmt, *args):  # silence the default stderr access log
            return

        def _send(self, code: int, body, content_type: str = "application/json") -> None:
            data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            self._code = code

        def _finish(self, started: float, client: str | None) -> None:
            elapsed = time.perf_counter() - started
            code = getattr(self, "_code", 0)
            app.metrics.inc("relay_requests_total", path=self.path, code=str(code))
            app.metrics.observe_seconds(elapsed)
            log("INFO", "request", method=self.command, path=self.path, code=code,
                client=client or "-", ms=round(elapsed * 1000, 2))

        def do_GET(self):
            started = time.perf_counter()
            client = None
            try:
                if self.path == "/healthz":
                    code, body = app.health()
                    self._send(code, body)
                elif self.path == "/metrics":
                    self._send(200, app.metrics.render().encode("utf-8"), "text/plain; version=0.0.4")
                elif self.path == "/totals":
                    client = app.authenticate(self.headers.get("X-Api-Key"))
                    if client is None:
                        self._reject_auth()
                    else:
                        self._send(200, {"totals": app.store.totals()})
                else:
                    self._send(404, {"error": "not found"})
            except Exception as exc:  # noqa: BLE001
                log("ERROR", "unhandled error", path=self.path, error=type(exc).__name__, detail=str(exc))
                self._send(500, {"error": "internal error"})
            finally:
                self._finish(started, client)

        def do_POST(self):
            started = time.perf_counter()
            client = None
            try:
                if self.path != "/events":
                    self._send(404, {"error": "not found"})
                    return
                presented = self.headers.get("X-Api-Key")
                client = app.authenticate(presented)
                if client is None:
                    self._reject_auth(presented)
                    return
                length = int(self.headers.get("Content-Length") or 0)
                if length > MAX_BODY:
                    self._send(413, {"error": "body too large"})
                    return
                try:
                    ev = json.loads(self.rfile.read(length) or b"null")
                except json.JSONDecodeError:
                    self._send(400, {"error": "body is not JSON"})
                    return
                problem = validate_event(ev)
                if problem:
                    app.metrics.inc("relay_events_total", result="invalid")
                    self._send(400, {"error": problem})
                    return
                result, next_seq = app.store.accept(ev, utc_now())
                app.metrics.inc("relay_events_total", result=result)
                if result == "gap":
                    log("WARN", "sequence gap", source=ev["source"], got=ev["seq"], expected=next_seq, client=client)
                    self._send(409, {"result": "gap", "expected": next_seq})
                else:
                    self._send(200, {"result": result, "next_seq": next_seq})
            except Exception as exc:  # noqa: BLE001
                log("ERROR", "unhandled error", path=self.path, error=type(exc).__name__, detail=str(exc))
                self._send(500, {"error": "internal error"})
            finally:
                self._finish(started, client)

        def _reject_auth(self, presented: str | None = None) -> None:
            app.metrics.inc("relay_auth_failures_total")
            log("WARN", "auth failed", path=self.path, key_hint=mask(presented))
            self._send(401, {"error": "unauthorized"})

    return Handler


def make_server(config: Config, host: str = "127.0.0.1") -> tuple[ThreadingHTTPServer, App]:
    app = App(config)
    httpd = ThreadingHTTPServer((host, config.port), make_handler(app))
    return httpd, app


def main() -> None:
    config = load_config()
    set_output(config.log_file)
    httpd, _ = make_server(config, host=config.host)
    log("INFO", "relay started", port=httpd.server_address[1], version=config.version)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("INFO", "relay stopping")


if __name__ == "__main__":
    main()
