import unittest

from idempotency_store import IdempotencyConflict, IdempotencyStore


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class IdempotencyStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock()
        self.store = IdempotencyStore(ttl_seconds=60, clock=self.clock)

    def test_first_lookup_is_new(self) -> None:
        result = self.store.lookup("k1", "hash-a")
        self.assertFalse(result.replayed)
        self.assertIsNone(result.response)

    def test_a_retry_replays_the_stored_response(self) -> None:
        self.store.store("k1", "hash-a", {"holdId": "h1"})
        result = self.store.lookup("k1", "hash-a")
        self.assertTrue(result.replayed)
        self.assertEqual(result.response, {"holdId": "h1"})

    def test_the_same_key_with_a_different_request_is_refused(self) -> None:
        self.store.store("k1", "hash-a", {"holdId": "h1"})
        with self.assertRaises(IdempotencyConflict):
            self.store.lookup("k1", "hash-b")
        with self.assertRaises(IdempotencyConflict):
            self.store.store("k1", "hash-b", {"holdId": "h2"})

    def test_entries_expire(self) -> None:
        self.store.store("k1", "hash-a", 1)
        self.clock.advance(59)
        self.assertTrue(self.store.lookup("k1", "hash-a").replayed)
        self.clock.advance(2)
        self.assertFalse(self.store.lookup("k1", "hash-a").replayed)
        self.assertEqual(len(self.store), 0)

    def test_an_expired_key_can_be_reused_with_another_request(self) -> None:
        self.store.store("k1", "hash-a", 1)
        self.clock.advance(61)
        self.store.store("k1", "hash-b", 2)
        self.assertEqual(self.store.lookup("k1", "hash-b").response, 2)

    def test_expired_entries_are_purged_on_write(self) -> None:
        self.store.store("a", "h", 1)
        self.store.store("b", "h", 2)
        self.clock.advance(61)
        self.store.store("c", "h", 3)
        self.assertEqual(len(self.store), 1)

    def test_rejects_a_non_positive_ttl(self) -> None:
        with self.assertRaises(ValueError):
            IdempotencyStore(ttl_seconds=0)


if __name__ == "__main__":
    unittest.main()
