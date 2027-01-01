import unittest

from csv_line import parse_line


class CsvLineTest(unittest.TestCase):
    def test_plain_fields(self):
        self.assertEqual(parse_line("a,b,c"), ["a", "b", "c"])

    def test_empty_fields_are_kept(self):
        self.assertEqual(parse_line("a,,c"), ["a", "", "c"])
        self.assertEqual(parse_line(""), [""])

    def test_commas_inside_quotes(self):
        self.assertEqual(parse_line('"a,b",c'), ["a,b", "c"])

    def test_doubled_quote_is_one_quote(self):
        self.assertEqual(parse_line('"say ""hi""",x'), ['say "hi"', "x"])

    def test_quoted_field_keeps_spaces(self):
        self.assertEqual(parse_line('" padded ",b'), [" padded ", "b"])

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError):
            parse_line('"open,end')


if __name__ == "__main__":
    unittest.main()
