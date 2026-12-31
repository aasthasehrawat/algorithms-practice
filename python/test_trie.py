import unittest

from trie import Trie


class TrieTest(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()
        for word in ["car", "cart", "carbon", "dog"]:
            self.trie.insert(word)

    def test_contains_only_complete_words(self):
        self.assertTrue(self.trie.contains("car"))
        self.assertTrue(self.trie.contains("carbon"))
        self.assertFalse(self.trie.contains("ca"))
        self.assertFalse(self.trie.contains("cargo"))

    def test_starts_with_matches_prefixes(self):
        self.assertTrue(self.trie.starts_with("ca"))
        self.assertTrue(self.trie.starts_with(""))
        self.assertFalse(self.trie.starts_with("dogo"))

    def test_prefix_walk_returns_sorted_words(self):
        self.assertEqual(self.trie.with_prefix("car"), ["car", "carbon", "cart"])
        self.assertEqual(self.trie.with_prefix("zz"), [])

    def test_limit_caps_the_walk(self):
        self.assertEqual(len(self.trie.with_prefix("car", limit=2)), 2)
        self.assertEqual(self.trie.with_prefix("car", limit=0), [])


if __name__ == "__main__":
    unittest.main()
