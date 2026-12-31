import unittest

from merge_intervals import merge


class MergeIntervalsTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(merge([]), [])

    def test_overlapping(self):
        self.assertEqual(merge([(1, 3), (2, 6), (8, 10), (15, 18)]), [(1, 6), (8, 10), (15, 18)])

    def test_touching_intervals_merge(self):
        self.assertEqual(merge([(1, 2), (2, 3)]), [(1, 3)])

    def test_contained_interval(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 5)]), [(1, 10)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(8, 10), (1, 3), (2, 6)]), [(1, 6), (8, 10)])

    def test_zero_length(self):
        self.assertEqual(merge([(5, 5), (5, 5), (6, 7)]), [(5, 5), (6, 7)])

    def test_single(self):
        self.assertEqual(merge([(1, 2)]), [(1, 2)])


if __name__ == "__main__":
    unittest.main()
