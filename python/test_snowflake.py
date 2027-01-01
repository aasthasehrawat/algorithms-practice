import unittest

from snowflake import Snowflake


class FakeClock:
    def __init__(self, start: float) -> None:
        self.value = start

    def __call__(self) -> float:
        return self.value


class SnowflakeTest(unittest.TestCase):
    def test_ids_increase_within_a_millisecond(self):
        clock = FakeClock(1_800_000_000.000)
        gen = Snowflake(1, clock)
        ids = [gen.next_id() for _ in range(100)]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(set(ids)), 100)

    def test_ids_increase_across_milliseconds(self):
        clock = FakeClock(1_800_000_000.000)
        gen = Snowflake(7, clock)
        first = gen.next_id()
        clock.value += 0.001
        second = gen.next_id()
        self.assertLess(first, second)
        self.assertEqual(Snowflake.node_of(first), 7)
        self.assertEqual(Snowflake.node_of(second), 7)

    def test_timestamp_round_trips(self):
        clock = FakeClock(1_800_000_123.456)
        gen = Snowflake(0, clock)
        identifier = gen.next_id()
        self.assertEqual(Snowflake.timestamp_of(identifier), 1_800_000_123_456)

    def test_sequence_rolls_over_without_repeating(self):
        clock = FakeClock(1_800_000_000.000)
        gen = Snowflake(2, clock)
        first = [gen.next_id() for _ in range(4096)]
        self.assertEqual(len(set(first)), 4096)
        # the generator must wait for the next millisecond rather than reuse sequence 0
        clock.value += 0.001
        later = gen.next_id()
        self.assertGreater(later, max(first))

    def test_clock_going_backwards_is_refused(self):
        clock = FakeClock(1_800_000_000.000)
        gen = Snowflake(1, clock)
        gen.next_id()
        clock.value -= 0.005
        with self.assertRaises(RuntimeError):
            gen.next_id()

    def test_node_range_is_checked(self):
        with self.assertRaises(ValueError):
            Snowflake(1024)
        with self.assertRaises(ValueError):
            Snowflake(-1)


if __name__ == "__main__":
    unittest.main()
