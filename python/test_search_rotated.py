import unittest

from search_rotated import search


class RotatedSearchTest(unittest.TestCase):
    def check(self, nums, target, expected):
        self.assertEqual(search(nums, target), expected, f"{nums} looking for {target}")

    def test_not_rotated(self):
        self.check([1, 2, 3, 4, 5], 3, 2)

    def test_rotated_left(self):
        self.check([4, 5, 6, 7, 0, 1, 2], 0, 4)
        self.check([4, 5, 6, 7, 0, 1, 2], 5, 1)
        self.check([4, 5, 6, 7, 0, 1, 2], 7, 3)

    def test_missing(self):
        self.check([4, 5, 6, 7, 0, 1, 2], 3, -1)

    def test_single(self):
        self.check([1], 1, 0)
        self.check([1], 0, -1)

    def test_two_elements(self):
        self.check([3, 1], 1, 1)
        self.check([3, 1], 3, 0)

    def test_duplicate_free_full_scan_agrees(self):
        nums = [7, 8, 9, 1, 2, 3, 4, 5, 6]
        for value in range(1, 10):
            self.check(nums, value, nums.index(value))


if __name__ == "__main__":
    unittest.main()
