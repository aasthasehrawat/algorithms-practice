import unittest

from base62 import decode, encode


class Base62Test(unittest.TestCase):
    def test_zero_and_small_numbers(self):
        self.assertEqual(encode(0), "0")
        self.assertEqual(encode(1), "1")
        self.assertEqual(encode(61), "Z")
        self.assertEqual(encode(62), "10")

    def test_round_trips_across_the_range(self):
        for n in [0, 1, 61, 62, 63, 3843, 3844, 10**9, 2**53 - 1]:
            self.assertEqual(decode(encode(n)), n, n)

    def test_longer_ids_for_bigger_numbers(self):
        self.assertEqual(len(encode(62**3 - 1)), 3)
        self.assertEqual(len(encode(62**3)), 4)

    def test_rejects_negative_and_bad_input(self):
        with self.assertRaises(ValueError):
            encode(-1)
        with self.assertRaises(ValueError):
            decode("")
        with self.assertRaises(ValueError):
            decode("abc-def")


if __name__ == "__main__":
    unittest.main()
