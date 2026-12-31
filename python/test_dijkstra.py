import unittest

from dijkstra import path_to, shortest_paths

GRAPH = {
    "a": [("b", 4), ("c", 1)],
    "b": [("d", 1)],
    "c": [("b", 2), ("d", 5)],
    "d": [],
}


class DijkstraTest(unittest.TestCase):
    def test_finds_the_cheaper_indirect_route(self):
        dist, prev = shortest_paths(GRAPH, "a")
        self.assertEqual(dist["d"], 4)
        self.assertEqual(path_to(prev, "a", "d"), ["a", "c", "b", "d"])

    def test_unreachable_nodes_are_absent(self):
        dist, prev = shortest_paths({"a": [], "b": [("a", 1)]}, "a")
        self.assertEqual(dist, {"a": 0.0})
        self.assertEqual(path_to(prev, "a", "b"), [])

    def test_start_to_itself_is_a_single_node(self):
        _, prev = shortest_paths(GRAPH, "a")
        self.assertEqual(path_to(prev, "a", "a"), ["a"])

    def test_negative_weight_is_rejected(self):
        with self.assertRaises(ValueError):
            shortest_paths({"a": [("b", -1)], "b": []}, "a")

    def test_unknown_start(self):
        with self.assertRaises(KeyError):
            shortest_paths(GRAPH, "z")


if __name__ == "__main__":
    unittest.main()
