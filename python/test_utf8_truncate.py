import unittest

from utf8_truncate import truncate_bytes


class Utf8TruncateTest(unittest.TestCase):
    def test_ascii_fits_exactly(self):
        self.assertEqual(truncate_bytes("abcdef", 3), "abc")

    def test_keeps_the_whole_string_when_it_fits(self):
        self.assertEqual(truncate_bytes("abc", 10), "abc")

    def test_never_splits_a_two_byte_character(self):
        # "é" is two bytes, so three bytes only buys one of them
        self.assertEqual(truncate_bytes("éé", 3), "é")
        self.assertEqual(len(truncate_bytes("éé", 3).encode("utf-8")), 2)

    def test_never_splits_a_four_byte_emoji(self):
        self.assertEqual(truncate_bytes("a🎟b", 4), "a")
        self.assertEqual(truncate_bytes("a🎟b", 5), "a🎟")
        self.assertEqual(truncate_bytes("a🎟b", 6), "a🎟b")

    def test_zero_limit_is_empty(self):
        self.assertEqual(truncate_bytes("anything", 0), "")

    def test_result_is_always_decodable(self):
        text = "₹ ticket 🎟 for café"
        for limit in range(0, 30):
            out = truncate_bytes(text, limit)
            self.assertLessEqual(len(out.encode("utf-8")), limit)
            out.encode("utf-8").decode("utf-8")

    def test_negative_limit_raises(self):
        with self.assertRaises(ValueError):
            truncate_bytes("x", -1)


if __name__ == "__main__":
    unittest.main()
