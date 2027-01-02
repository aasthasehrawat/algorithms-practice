import unittest

from semver import compare, parse


class SemverTest(unittest.TestCase):
    def test_parses_the_parts(self):
        v = parse("1.2.3-beta.1+build.9")
        self.assertEqual((v.major, v.minor, v.patch), (1, 2, 3))
        self.assertEqual(v.prerelease, ("beta", "1"))
        self.assertEqual(v.build, "build.9")
        self.assertEqual(str(v), "1.2.3-beta.1+build.9")

    def test_orders_by_core_numbers(self):
        self.assertEqual(compare(parse("1.0.0"), parse("1.0.1")), -1)
        self.assertEqual(compare(parse("2.0.0"), parse("1.9.9")), 1)
        self.assertEqual(compare(parse("1.2.3"), parse("1.2.3")), 0)

    def test_prerelease_sorts_before_release(self):
        self.assertEqual(compare(parse("1.0.0-alpha"), parse("1.0.0")), -1)
        self.assertEqual(compare(parse("1.0.0"), parse("1.0.0-alpha")), 1)

    def test_numeric_identifiers_sort_below_words(self):
        self.assertEqual(compare(parse("1.0.0-1"), parse("1.0.0-alpha")), -1)

    def test_prerelease_chain_follows_the_spec_example(self):
        order = [
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0-alpha.beta",
            "1.0.0-beta",
            "1.0.0-beta.2",
            "1.0.0-beta.11",
            "1.0.0-rc.1",
            "1.0.0",
        ]
        for earlier, later in zip(order, order[1:]):
            self.assertEqual(compare(parse(earlier), parse(later)), -1, f"{earlier} < {later}")

    def test_build_metadata_is_ignored(self):
        self.assertEqual(compare(parse("1.0.0+a"), parse("1.0.0+b")), 0)

    def test_leading_zeroes_and_short_forms_are_refused(self):
        for bad in ["1.0", "01.0.0", "1.0.0-", "v1.0.0", "1.0.0.0"]:
            with self.assertRaises(ValueError, msg=bad):
                parse(bad)


if __name__ == "__main__":
    unittest.main()
