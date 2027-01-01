import unittest

from pagination import DEFAULT_LIMIT, MAX_LIMIT, parse_page


class PaginationTest(unittest.TestCase):
    def test_defaults(self):
        page = parse_page(None, None)
        self.assertEqual(page.limit, DEFAULT_LIMIT)
        self.assertEqual(page.offset, 0)

    def test_empty_strings_are_defaults(self):
        page = parse_page("", "")
        self.assertEqual((page.limit, page.offset), (DEFAULT_LIMIT, 0))

    def test_normal_values_pass_through(self):
        page = parse_page("50", "100")
        self.assertEqual((page.limit, page.offset), (50, 100))

    def test_limit_is_clamped_at_both_ends(self):
        self.assertEqual(parse_page("1000", "0").limit, MAX_LIMIT)
        self.assertEqual(parse_page("0", "0").limit, 1)
        self.assertEqual(parse_page("-5", "0").limit, 1)

    def test_negative_offset_becomes_zero(self):
        self.assertEqual(parse_page("10", "-20").offset, 0)

    def test_non_numbers_raise(self):
        with self.assertRaises(ValueError):
            parse_page("ten", "0")
        with self.assertRaises(ValueError):
            parse_page("10", "later")


if __name__ == "__main__":
    unittest.main()
