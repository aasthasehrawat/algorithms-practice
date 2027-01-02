import random
import unittest

from backoff_jitter import equal_jitter, full_jitter


class BackoffJitterTest(unittest.TestCase):
    def test_full_jitter_stays_under_the_ceiling(self):
        rng = random.Random(7)
        for attempt in range(8):
            ceiling = min(30_000, 100 * 2 ** attempt)
            for _ in range(50):
                delay = full_jitter(attempt, rng=rng)
                self.assertGreaterEqual(delay, 0)
                self.assertLess(delay, ceiling)

    def test_equal_jitter_never_returns_zero(self):
        rng = random.Random(7)
        for attempt in range(6):
            ceiling = min(30_000, 100 * 2 ** attempt)
            for _ in range(50):
                delay = equal_jitter(attempt, rng=rng)
                self.assertGreaterEqual(delay, ceiling / 2)
                self.assertLessEqual(delay, ceiling)

    def test_the_cap_is_respected(self):
        rng = random.Random(1)
        self.assertLess(full_jitter(20, cap_ms=5000, rng=rng), 5000)
        self.assertLessEqual(equal_jitter(20, cap_ms=5000, rng=rng), 5000)

    def test_the_same_seed_gives_the_same_delays(self):
        a = [full_jitter(i, rng=random.Random(3)) for i in range(4)]
        b = [full_jitter(i, rng=random.Random(3)) for i in range(4)]
        self.assertEqual(a, b)

    def test_silly_arguments_are_refused(self):
        for bad in [(-1, 100, 1000), (0, 0, 1000), (0, 100, 0)]:
            with self.assertRaises(ValueError):
                full_jitter(bad[0], bad[1], bad[2])


if __name__ == "__main__":
    unittest.main()
