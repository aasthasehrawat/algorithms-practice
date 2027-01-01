import unittest
from datetime import datetime, timezone

from retry_after import parse_retry_after

NOW = datetime(2027, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


class RetryAfterTest(unittest.TestCase):
    def test_delay_in_seconds(self):
        self.assertEqual(parse_retry_after("120", NOW), 120)
        self.assertEqual(parse_retry_after("0", NOW), 0)

    def test_http_date_in_the_future(self):
        self.assertEqual(parse_retry_after("Fri, 01 Jan 2027 12:01:30 GMT", NOW), 90)

    def test_http_date_in_the_past_clamps_to_zero(self):
        self.assertEqual(parse_retry_after("Fri, 01 Jan 2027 11:59:00 GMT", NOW), 0)

    def test_whitespace_is_ignored(self):
        self.assertEqual(parse_retry_after("  45 ", NOW), 45)

    def test_garbage_raises(self):
        for bad in ["", "   ", "soon", "12.5"]:
            with self.assertRaises(ValueError):
                parse_retry_after(bad, NOW)

    def test_naive_http_date_is_read_as_utc(self):
        self.assertEqual(parse_retry_after("Fri, 01 Jan 2027 12:00:10 GMT", NOW), 10)


if __name__ == "__main__":
    unittest.main()
