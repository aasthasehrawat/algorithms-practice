import unittest

from url_query import build_query, first, parse_query


class UrlQueryTest(unittest.TestCase):
    def test_repeated_keys_keep_every_value(self):
        parsed = parse_query("tag=python&tag=go&page=2")
        self.assertEqual(parsed["tag"], ["python", "go"])
        self.assertEqual(parsed["page"], ["2"])

    def test_a_key_without_a_value_is_empty(self):
        self.assertEqual(parse_query("flag&x=1"), {"flag": [""], "x": ["1"]})

    def test_plus_and_percent_are_decoded(self):
        self.assertEqual(parse_query("q=two+words&q=a%26b"), {"q": ["two words", "a&b"]})

    def test_leading_question_mark_and_blank_chunks(self):
        self.assertEqual(parse_query("?a=1&&b=2"), {"a": ["1"], "b": ["2"]})
        self.assertEqual(parse_query(""), {})

    def test_build_sorts_keys_and_keeps_value_order(self):
        self.assertEqual(build_query({"b": ["2"], "a": ["1", "3"]}), "a=1&a=3&b=2")

    def test_build_escapes_reserved_characters(self):
        self.assertEqual(build_query({"q": ["a&b c"]}), "q=a%26b%20c")

    def test_round_trip(self):
        original = {"tag": ["python", "go"], "q": ["two words"]}
        self.assertEqual(parse_query(build_query(original)), original)

    def test_first_returns_the_leading_value_or_default(self):
        self.assertEqual(first("page=2&page=3", "page"), "2")
        self.assertIsNone(first("page=2", "missing"))
        self.assertEqual(first("page=2", "missing", "0"), "0")


if __name__ == "__main__":
    unittest.main()
