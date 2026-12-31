import unittest

from bloom_filter import BloomFilter


class BloomFilterTest(unittest.TestCase):
    def test_never_reports_a_false_negative(self) -> None:
        bloom = BloomFilter(capacity=1000)
        items = [f"item-{i}" for i in range(1000)]
        bloom.add_all(items)
        for item in items:
            self.assertIn(item, bloom)

    def test_false_positive_rate_stays_near_the_target(self) -> None:
        bloom = BloomFilter(capacity=1000, false_positive_rate=0.01)
        bloom.add_all(f"member-{i}" for i in range(1000))
        false_positives = sum(1 for i in range(5000) if f"stranger-{i}" in bloom)
        self.assertLess(false_positives / 5000, 0.05)

    def test_an_empty_filter_contains_nothing(self) -> None:
        bloom = BloomFilter(capacity=100)
        self.assertNotIn("anything", bloom)
        self.assertEqual(bloom.fill_ratio, 0)

    def test_sizing_follows_the_formula(self) -> None:
        bloom = BloomFilter(capacity=1000, false_positive_rate=0.01)
        self.assertAlmostEqual(bloom.bit_count, 9586, delta=5)
        self.assertEqual(bloom.hash_count, 7)

    def test_tracks_what_was_added(self) -> None:
        bloom = BloomFilter(capacity=10)
        bloom.add("a")
        bloom.add("b")
        self.assertEqual(bloom.items_added, 2)
        self.assertGreater(bloom.fill_ratio, 0)

    def test_rejects_bad_configuration(self) -> None:
        with self.assertRaises(ValueError):
            BloomFilter(capacity=0)
        with self.assertRaises(ValueError):
            BloomFilter(capacity=10, false_positive_rate=0)
        with self.assertRaises(ValueError):
            BloomFilter(capacity=10, false_positive_rate=1)


if __name__ == "__main__":
    unittest.main()
