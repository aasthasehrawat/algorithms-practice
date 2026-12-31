import unittest

from sliding_window_limiter import SlidingWindowLimiter


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def tick(self, dt):
        self.t += dt


class SlidingWindowTest(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.limiter = SlidingWindowLimiter(3, 10, clock=self.clock)

    def test_allows_up_to_the_limit(self):
        self.assertEqual([self.limiter.allow() for _ in range(4)], [True, True, True, False])

    def test_window_slides(self):
        for _ in range(3):
            self.limiter.allow()
        self.clock.tick(9.9)
        self.assertFalse(self.limiter.allow())
        self.clock.tick(0.2)
        self.assertTrue(self.limiter.allow())

    def test_retry_after_counts_from_the_oldest_event(self):
        for _ in range(3):
            self.limiter.allow()
        self.clock.tick(4)
        self.assertAlmostEqual(self.limiter.retry_after(), 6.0)
        self.clock.tick(6)
        self.assertEqual(self.limiter.retry_after(), 0.0)

    def test_old_events_do_not_count(self):
        for _ in range(3):
            self.limiter.allow()
        self.clock.tick(11)
        self.assertTrue(self.limiter.allow())
        self.assertTrue(self.limiter.allow())
        self.assertTrue(self.limiter.allow())
        self.assertFalse(self.limiter.allow())

    def test_rejects_bad_config(self):
        with self.assertRaises(ValueError):
            SlidingWindowLimiter(0, 1)
        with self.assertRaises(ValueError):
            SlidingWindowLimiter(1, 0)


if __name__ == "__main__":
    unittest.main()
