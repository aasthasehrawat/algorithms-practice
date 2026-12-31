import unittest

from dependency_order import CycleError, startup_order


class StartupOrderTest(unittest.TestCase):
    def test_orders_dependencies_first(self) -> None:
        order = startup_order(
            ["api", "db", "cache", "worker"],
            {"api": ["db", "cache"], "worker": ["db"]},
        )
        self.assertEqual(order.index("db") < order.index("api"), True)
        self.assertEqual(order.index("cache") < order.index("api"), True)
        self.assertEqual(order.index("db") < order.index("worker"), True)
        self.assertEqual(sorted(order), ["api", "cache", "db", "worker"])

    def test_independent_nodes_keep_input_order(self) -> None:
        self.assertEqual(startup_order(["a", "b", "c"], {}), ["a", "b", "c"])

    def test_reports_the_cycle_members(self) -> None:
        with self.assertRaises(CycleError) as caught:
            startup_order(["a", "b", "c"], {"a": ["b"], "b": ["c"], "c": ["a"]})
        self.assertEqual(caught.exception.remaining, ["a", "b", "c"])
        self.assertIn("a, b, c", str(caught.exception))

    def test_a_node_blocked_by_a_cycle_is_named_too(self) -> None:
        with self.assertRaises(CycleError) as caught:
            startup_order(
                ["a", "b", "top"],
                {"a": ["b"], "b": ["a"], "top": ["a"]},
            )
        self.assertEqual(sorted(caught.exception.remaining), ["a", "b", "top"])

    def test_rejects_unknown_names(self) -> None:
        with self.assertRaises(KeyError):
            startup_order(["a"], {"b": []})
        with self.assertRaises(KeyError):
            startup_order(["a"], {"a": ["ghost"]})


if __name__ == "__main__":
    unittest.main()
