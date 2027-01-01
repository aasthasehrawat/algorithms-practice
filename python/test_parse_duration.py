import unittest

from parse_duration import parse_duration


class ParseDurationTest(unittest.TestCase):
    def test_single_units(self):
        self.assertEqual(parse_duration("30s"), 30)
        self.assertEqual(parse_duration("5m"), 300)
        self.assertEqual(parse_duration("2h"), 7200)
        self.assertEqual(parse_duration("1d"), 86400)

    def test_combined_units(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("2d12h"), 216000)
        self.assertEqual(parse_duration("1h1m1s"), 3661)

    def test_bare_number_is_seconds(self):
        self.assertEqual(parse_duration("90"), 90)

    def test_case_and_spaces_are_ignored(self):
        self.assertEqual(parse_duration("  1H30M "), 5400)

    def test_rejects_out_of_order_units(self):
        with self.assertRaises(ValueError):
            parse_duration("30m1h")

    def test_rejects_garbage(self):
        for bad in ["", "   ", "1x", "h", "1h30", "-5m", "1.5h"]:
            with self.assertRaises(ValueError):
                parse_duration(bad)


if __name__ == "__main__":
    unittest.main()
