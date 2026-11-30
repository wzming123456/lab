"""Workshop 3-1. These tests fail until relay.auth.verify() is implemented."""
import unittest
from unittest import mock

from relay import auth

KEYS = {
    "demo-client": auth.hash_key("lab-demo-key-7f3a"),
    "report-bot": auth.hash_key("lab-report-key-91c2"),
}


class VerifyTest(unittest.TestCase):
    def test_valid_key_returns_client_name(self):
        self.assertEqual(auth.verify("lab-demo-key-7f3a", KEYS), "demo-client")
        self.assertEqual(auth.verify("lab-report-key-91c2", KEYS), "report-bot")

    def test_wrong_key_returns_none(self):
        self.assertIsNone(auth.verify("lab-demo-key-7f3b", KEYS))

    def test_missing_or_empty_key_returns_none(self):
        self.assertIsNone(auth.verify(None, KEYS))
        self.assertIsNone(auth.verify("", KEYS))

    def test_raw_digest_is_not_accepted_as_a_key(self):
        # Someone who reads keys.json must not be able to log in with the digest itself.
        self.assertIsNone(auth.verify(KEYS["demo-client"], KEYS))

    def test_compare_digest_is_used(self):
        with mock.patch("hmac.compare_digest", wraps=__import__("hmac").compare_digest) as spy:
            auth.verify("lab-demo-key-7f3a", KEYS)
        self.assertTrue(spy.called, "use hmac.compare_digest, not ==")


class LoadKeysTest(unittest.TestCase):
    def test_example_file_loads(self):
        keys = auth.load_keys("data/keys.json")
        self.assertEqual(set(keys), {"demo-client", "report-bot"})


if __name__ == "__main__":
    unittest.main()
