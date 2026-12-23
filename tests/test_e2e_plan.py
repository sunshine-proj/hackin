"""Checks how the end-to-end test groups challenges. Starts no containers."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "e2e"))

from play_challenges import plan  # noqa: E402

GAME = {"locked": True, "challenges": [{"id": "one"}, {"id": "two"}, {"id": "three"}]}
OPEN = {"locked": False, "challenges": [{"id": "one"}, {"id": "other"}]}


class PlanTest(unittest.TestCase):
    def test_levels_are_played_in_order_by_one_account(self) -> None:
        sequences = plan([OPEN, GAME], ["three", "two", "one", "other"])
        self.assertEqual(sequences, [["one", "two", "three"], ["other"]])

    def test_a_named_level_brings_the_levels_before_it(self) -> None:
        self.assertEqual(plan([GAME], ["two"]), [["one", "two"]])

    def test_challenges_outside_locked_paths_are_played_alone(self) -> None:
        self.assertEqual(plan([OPEN], ["other", "one"]), [["one"], ["other"]])


if __name__ == "__main__":
    unittest.main()
