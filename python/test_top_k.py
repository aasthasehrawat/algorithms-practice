import unittest

from top_k import top_k


class TopKTest(unittest.TestCase):
    def test_orders_by_frequency(self):
        words = ["a", "b", "a", "c", "a", "b"]
        self.assertEqual(top_k(words, 2), ["a", "b"])

    def test_ties_are_alphabetical(self):
        self.assertEqual(top_k(["b", "a", "c"], 2), ["a", "b"])

    def test_k_larger_than_input(self):
        self.assertEqual(sorted(top_k(["x"], 5)), ["x"])

    def test_k_zero(self):
        self.assertEqual(top_k(["a"], 0), [])

    def test_empty_input(self):
        self.assertEqual(top_k([], 3), [])

    def test_large_case(self):
        words = [f"w{i % 50}" for i in range(500)]
        result = top_k(words, 3)
        # every word appears 10 times, so the tie breaks alphabetically
        self.assertEqual(result, ["w0", "w1", "w10"])


if __name__ == "__main__":
    unittest.main()
