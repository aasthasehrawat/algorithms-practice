import unittest

from cidr import best_match, contains, parse_network


class CidrTest(unittest.TestCase):
    def test_contains_inside_and_outside(self):
        net = parse_network("10.0.0.0/8")
        self.assertTrue(contains(net, "10.1.2.3"))
        self.assertTrue(contains(net, "10.255.255.255"))
        self.assertFalse(contains(net, "11.0.0.1"))

    def test_bare_address_is_one_host(self):
        net = parse_network("192.168.1.5")
        self.assertEqual(str(net), "192.168.1.5/32")
        self.assertTrue(contains(net, "192.168.1.5"))
        self.assertFalse(contains(net, "192.168.1.6"))

    def test_family_mismatch_is_not_a_match(self):
        self.assertFalse(contains(parse_network("10.0.0.0/8"), "2001:db8::1"))
        self.assertFalse(contains(parse_network("2001:db8::/32"), "10.0.0.1"))

    def test_best_match_picks_the_longest_prefix(self):
        nets = [parse_network("10.0.0.0/8"), parse_network("10.1.0.0/16"), parse_network("10.1.2.0/24")]
        self.assertEqual(str(best_match(nets, "10.1.2.9")), "10.1.2.0/24")
        self.assertEqual(str(best_match(nets, "10.2.0.1")), "10.0.0.0/8")

    def test_best_match_without_a_hit(self):
        self.assertIsNone(best_match([parse_network("10.0.0.0/8")], "192.0.2.1"))

    def test_garbage_is_refused(self):
        with self.assertRaises(ValueError):
            parse_network("10.0.0.0/99")
        with self.assertRaises(ValueError):
            contains(parse_network("10.0.0.0/8"), "not-an-ip")


if __name__ == "__main__":
    unittest.main()
