import unittest

from union_find import UnionFind


class UnionFindTest(unittest.TestCase):
    def test_starts_fully_disconnected(self):
        uf = UnionFind(4)
        self.assertEqual(uf.components, 4)
        self.assertFalse(uf.connected(0, 1))

    def test_union_merges_and_reports_size(self):
        uf = UnionFind(4)
        self.assertTrue(uf.union(0, 1))
        self.assertTrue(uf.union(1, 2))
        self.assertTrue(uf.connected(0, 2))
        self.assertEqual(uf.component_size(2), 3)
        self.assertEqual(uf.components, 2)

    def test_union_twice_is_a_no_op(self):
        uf = UnionFind(3)
        uf.union(0, 1)
        self.assertFalse(uf.union(1, 0))
        self.assertEqual(uf.components, 2)

    def test_find_survives_a_long_chain(self):
        uf = UnionFind(1000)
        for i in range(999):
            uf.union(i, i + 1)
        self.assertEqual(uf.components, 1)
        self.assertEqual(uf.find(0), uf.find(999))

    def test_rejects_negative_size(self):
        with self.assertRaises(ValueError):
            UnionFind(-1)


if __name__ == "__main__":
    unittest.main()
