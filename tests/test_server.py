"""End-to-end tests against a real server on a free local port. Needs Workshop 3-1 (auth) done."""
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from relay.config import Config
from relay.server import make_server

KEY = "lab-demo-key-7f3a"


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        config = Config(
            port=0,
            db_path=str(Path(cls.tmp.name) / "relay.db"),
            keys_file="data/keys.json",
            version="test",
            log_file="",
            host="127.0.0.1",
        )
        cls.httpd, cls.app = make_server(config)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.app.store.close()
        cls.tmp.cleanup()

    def call(self, method, path, body=None, key=KEY):
        data = None if body is None else json.dumps(body).encode()
        headers = {"Content-Type": "application/json"}
        if key is not None:
            headers["X-Api-Key"] = key
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                raw = resp.read()
                return resp.status, raw
        except urllib.error.HTTPError as err:
            return err.code, err.read()

    def event(self, seq, source="t-src", **kw):
        d = {"event_id": f"{source}-{seq}", "source": source, "seq": seq, "sku": "A100",
             "delta": 1, "ts": "2026-03-02T01:00:00Z"}
        d.update(kw)
        return d

    def test_healthz_ok(self):
        code, raw = self.call("GET", "/healthz", key=None)
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(raw)["status"], "ok")

    def test_missing_key_is_401(self):
        code, _ = self.call("POST", "/events", self.event(1), key=None)
        self.assertEqual(code, 401)

    def test_wrong_key_is_401(self):
        code, _ = self.call("POST", "/events", self.event(1), key="nope")
        self.assertEqual(code, 401)

    def test_accept_duplicate_gap(self):
        src = "flow"
        self.assertEqual(self.call("POST", "/events", self.event(1, src))[0], 200)
        code, raw = self.call("POST", "/events", self.event(1, src))
        self.assertEqual((code, json.loads(raw)["result"]), (200, "duplicate"))
        code, raw = self.call("POST", "/events", self.event(3, src))
        self.assertEqual((code, json.loads(raw)), (409, {"result": "gap", "expected": 2}))

    def test_invalid_ts_is_400(self):
        code, raw = self.call("POST", "/events", self.event(1, "bad", ts="2026-03-02 01:00:00"))
        self.assertEqual(code, 400)
        self.assertIn("UTC", json.loads(raw)["error"])

    def test_string_delta_is_400(self):
        code, _ = self.call("POST", "/events", self.event(1, "bad2", delta="5"))
        self.assertEqual(code, 400)

    def test_metrics_count_auth_failures(self):
        self.call("POST", "/events", self.event(1), key="nope")
        code, raw = self.call("GET", "/metrics", key=None)
        self.assertEqual(code, 200)
        self.assertIn("relay_auth_failures_total", raw.decode())


if __name__ == "__main__":
    unittest.main()
