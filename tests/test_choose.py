"""choose, cycle_choose and wchoose, beyond the comparison with Tidal in test_golden."""

import unittest
from collections import Counter

from uzupy import *  # noqa: F403


def values(pattern, cycles=1):
    return [h.value for h in pattern(0, cycles)]


class ChooseTest(unittest.TestCase):
    def test_note_names(self):
        """Every option is used, and note names become numbers, as they do in note("c e")."""
        self.assertEqual({v["note"] for v in values(note(choose("c", "e", "g4").segment(8)), 8)}, {0, 4, -5})
        self.assertEqual(values(note(cat("c", "ef")), 2), [{"note": 0}, {"note": 3}])
        with self.assertRaisesRegex(ValueError, "note name: bd"):
            values(note(choose("bd").segment(1)))

    def test_weights(self):
        count = Counter(values(wchoose(("bd", 3), ("sn", 1), ("cp", 0)).segment(16), 500))
        self.assertEqual(set(count), {"bd", "sn"})
        self.assertAlmostEqual(count["bd"] / count["sn"], 3, delta=0.3)

    def test_nothing_to_choose(self):
        """Tidal stops with an error here."""
        for name, pattern in (("no options", wchoose()), ("no weight", wchoose(("bd", 0), ("sn", 0)))):
            with self.subTest(name):
                self.assertEqual(values(pattern.segment(4)), [])
        self.assertEqual(values(cycle_choose()), [])

    def test_wrong_arguments(self):
        for wrong in (lambda: choose(["bd", "sn"]), lambda: cycle_choose(["bd", "sn"])):
            with self.assertRaisesRegex(TypeError, "one by one"):
                wrong()
        for wrong in (lambda: wchoose("bd", "sn"), lambda: wchoose([("bd", 3), ("sn", 1)]), lambda: wchoose(("bd", 1, 2))):
            with self.assertRaisesRegex(TypeError, "with its weight"):
                wrong()


if __name__ == "__main__":
    unittest.main()
