import unittest

from relay.logs import mask


class MaskTest(unittest.TestCase):
    def test_shows_only_last_four(self):
        self.assertEqual(mask("lab-demo-key-7f3a"), "****7f3a")

    def test_empty(self):
        self.assertEqual(mask(None), "")
        self.assertEqual(mask(""), "")


if __name__ == "__main__":
    unittest.main()
