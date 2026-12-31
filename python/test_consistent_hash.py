import unittest

from consistent_hash import ConsistentHashRing


class ConsistentHashRingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.ring = ConsistentHashRing(["cache-a", "cache-b", "cache-c"], virtual_nodes=50)
        self.keys = [f"user:{i}" for i in range(1000)]

    def test_a_key_always_maps_to_the_same_node(self) -> None:
        first = self.ring.get_node("user:42")
        for _ in range(5):
            self.assertEqual(self.ring.get_node("user:42"), first)

    def test_every_key_maps_to_a_known_node(self) -> None:
        for key in self.keys:
            self.assertIn(self.ring.get_node(key), ["cache-a", "cache-b", "cache-c"])

    def test_removing_a_node_only_moves_that_node_s_keys(self) -> None:
        before = {key: self.ring.get_node(key) for key in self.keys}
        self.ring.remove_node("cache-b")
        moved = [key for key, node in before.items() if node != "cache-b" and self.ring.get_node(key) != node]
        self.assertEqual(moved, [])
        self.assertEqual(self.ring.get_node("user:42") is None, False)

    def test_adding_a_node_moves_about_one_share_of_the_keys(self) -> None:
        before = {key: self.ring.get_node(key) for key in self.keys}
        self.ring.add_node("cache-d")
        moved = sum(1 for key, node in before.items() if self.ring.get_node(key) != node)
        self.assertGreater(moved, 0)
        self.assertLess(moved, len(self.keys) // 2)

    def test_virtual_nodes_spread_the_load(self) -> None:
        counts = self.ring.distribution(self.keys)
        self.assertEqual(sum(counts.values()), len(self.keys))
        for node, count in counts.items():
            self.assertGreater(count, len(self.keys) // 10, f"{node} got {count} keys")

    def test_an_empty_ring_returns_none(self) -> None:
        empty = ConsistentHashRing()
        self.assertIsNone(empty.get_node("anything"))
        empty.add_node("only")
        self.assertEqual(empty.get_node("anything"), "only")

    def test_adding_the_same_node_twice_changes_nothing(self) -> None:
        before = self.ring.get_node("user:1")
        self.ring.add_node("cache-a")
        self.assertEqual(self.ring.get_node("user:1"), before)
        self.assertEqual(len(self.ring.nodes), 3)

    def test_rejects_zero_virtual_nodes(self) -> None:
        with self.assertRaises(ValueError):
            ConsistentHashRing(virtual_nodes=0)


if __name__ == "__main__":
    unittest.main()
