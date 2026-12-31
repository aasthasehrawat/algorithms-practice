import unittest

from token_bucket import TokenBucket


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TokenBucketTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock()
        self.bucket = TokenBucket(capacity=3, rate_per_second=2, clock=self.clock)

    def test_spends_the_burst_then_refuses(self) -> None:
        for _ in range(3):
            self.assertTrue(self.bucket.take().allowed)
        refused = self.bucket.take()
        self.assertFalse(refused.allowed)
        self.assertEqual(refused.remaining, 0)
        self.assertEqual(refused.retry_after, 0.5)

    def test_refills_at_the_configured_rate(self) -> None:
        for _ in range(3):
            self.bucket.take()
        self.clock.advance(1.0)
        self.assertAlmostEqual(self.bucket.tokens, 2.0)
        self.assertTrue(self.bucket.take().allowed)

    def test_never_exceeds_capacity(self) -> None:
        self.clock.advance(60)
        self.assertEqual(self.bucket.tokens, 3)
        self.assertTrue(self.bucket.take().allowed)
        self.assertEqual(self.bucket.tokens, 2)

    def test_partial_refill_is_not_enough_for_an_expensive_request(self) -> None:
        for _ in range(3):
            self.bucket.take()
        self.clock.advance(0.25)
        refused = self.bucket.take(cost=2)
        self.assertFalse(refused.allowed)
        self.assertEqual(refused.remaining, 0.5)
        self.assertEqual(refused.retry_after, 0.75)

    def test_rejects_bad_configuration(self) -> None:
        with self.assertRaises(ValueError):
            TokenBucket(capacity=0, rate_per_second=1)
        with self.assertRaises(ValueError):
            TokenBucket(capacity=1, rate_per_second=0)
        with self.assertRaises(ValueError):
            self.bucket.take(cost=0)


if __name__ == "__main__":
    unittest.main()
