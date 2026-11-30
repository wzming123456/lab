import unittest

from relay.store import Store


def ev(seq, event_id=None, source="dock-north", sku="A100", delta=5):
    return {
        "event_id": event_id or f"{source}-{seq}",
        "source": source,
        "seq": seq,
        "sku": sku,
        "delta": delta,
        "ts": "2026-03-02T01:00:00Z",
    }


NOW = "2026-03-02T01:00:01Z"


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")

    def tearDown(self):
        self.store.close()

    def test_first_event_of_a_new_source_is_accepted(self):
        self.assertEqual(self.store.accept(ev(1), NOW), ("accepted", 2))

    def test_in_order_events_are_accepted(self):
        self.store.accept(ev(1), NOW)
        self.assertEqual(self.store.accept(ev(2), NOW), ("accepted", 3))

    def test_resend_of_an_old_seq_is_a_duplicate(self):
        self.store.accept(ev(1), NOW)
        self.store.accept(ev(2), NOW)
        self.assertEqual(self.store.accept(ev(1), NOW), ("duplicate", 3))

    def test_seq_ahead_is_a_gap_and_nothing_is_stored(self):
        self.store.accept(ev(1), NOW)
        self.assertEqual(self.store.accept(ev(3), NOW), ("gap", 2))
        self.assertEqual(self.store.totals(), {"A100": 5})

    def test_gap_then_resend_recovers(self):
        self.store.accept(ev(1), NOW)
        self.store.accept(ev(3), NOW)
        self.assertEqual(self.store.accept(ev(2), NOW), ("accepted", 3))
        self.assertEqual(self.store.accept(ev(3), NOW), ("accepted", 4))

    def test_reused_event_id_is_not_counted_twice(self):
        self.store.accept(ev(1, event_id="x-1"), NOW)
        self.assertEqual(self.store.accept(ev(2, event_id="x-1"), NOW), ("duplicate", 3))
        self.assertEqual(self.store.totals(), {"A100": 5})

    def test_sources_are_independent(self):
        self.store.accept(ev(1, source="dock-north"), NOW)
        self.assertEqual(self.store.accept(ev(1, source="dock-south"), NOW), ("accepted", 2))

    def test_totals_sum_per_sku(self):
        self.store.accept(ev(1, sku="A100", delta=5), NOW)
        self.store.accept(ev(2, sku="B200", delta=-3), NOW)
        self.store.accept(ev(3, sku="A100", delta=10), NOW)
        self.assertEqual(self.store.totals(), {"A100": 15, "B200": -3})


if __name__ == "__main__":
    unittest.main()
