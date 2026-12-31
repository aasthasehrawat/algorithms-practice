import unittest

from lfu_cache import LFUCache


class LFUCacheTest(unittest.TestCase):
    def test_returns_stored_values(self):
        cache = LFUCache(2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)
        self.assertIsNone(cache.get("missing"))

    def test_evicts_the_least_frequently_used(self):
        cache = LFUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")
        cache.put("c", 3)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)

    def test_ties_evict_the_oldest(self):
        cache = LFUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_update_keeps_the_key_and_raises_its_frequency(self):
        cache = LFUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("a", 9)
        cache.put("c", 3)
        self.assertEqual(cache.get("a"), 9)
        self.assertIsNone(cache.get("b"))

    def test_zero_capacity_stores_nothing(self):
        cache = LFUCache(0)
        cache.put("a", 1)
        self.assertIsNone(cache.get("a"))


if __name__ == "__main__":
    unittest.main()
