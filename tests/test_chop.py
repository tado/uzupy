"""chop and gap, beyond the comparison with Tidal in test_golden."""

import unittest
from fractions import Fraction

from uzupy import *  # noqa: F403


def grains(pattern, begin, end):
    return sorted((h.whole[0], h.value["s"], h.value["begin"]) for h in pattern(begin, end) if h.has_onset())


class ChopTest(unittest.TestCase):
    def test_short_queries_give_the_same_grains(self):
        """The engine asks for a few hundredths of a cycle at a time."""
        pattern = s("bev/3 [sn cp]*2, hh*5")
        for name, cut in (("chop", pattern.chop("<8 5>")), ("gap", pattern.gap("<8 5>"))):
            with self.subTest(name):
                step = Fraction(9, 320)
                pieces = [g for i in range(320) for g in grains(cut, i * step, (i + 1) * step)]
                self.assertEqual(sorted(pieces), grains(cut, 0, 9))

    def test_long_event_inside_a_step(self):
        """Tidal drops the grains after the first cycle here, because it loses track of the length."""
        self.assertEqual(
            [(float(t), start) for t, name, start in grains(s("bev/2 sn").chop(4), 0, 2) if name == "bev"],
            [(0, 0), (0.25, 0.25), (1, 0.5), (1.25, 0.75)],
        )

    def test_gap_leaves_the_sample_number_alone(self):
        """Tidal sets n to 1 here, which plays a different sample than chop does."""
        self.assertEqual([h.value for h in s("bd").gap(2)(0, 1)], [{"s": "bd", "begin": 0.0, "end": 0.5}])
        self.assertEqual([h.value["n"] for h in s("bd:3").gap(2)(0, 1)], [3])

    def test_values_without_a_name(self):
        with self.assertRaisesRegex(TypeError, "Name the value"):
            mini("1 2").chop(2)(0, 1)


if __name__ == "__main__":
    unittest.main()
