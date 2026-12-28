"""Mistakes in scale(). The notes themselves are checked in test_golden.py."""

import unittest

from uzupy import MiniError, irand, n, raise_degree, scale, scale_with, sine


class ScaleTest(unittest.TestCase):
    def notes(self, *args):
        return [h.value for h in scale(*args)(0, 1)]

    def test_accepts_numbers_and_patterns(self):
        self.assertEqual(self.notes("yu", 6), [15])
        self.assertEqual(self.notes("yu", 6.0), [15])
        self.assertEqual(len(self.notes("yu", irand(10).segment(4))), 4)

    def test_unknown_name_suggests_similar_ones(self):
        with self.assertRaisesRegex(ValueError, "no scale called majr. Did you mean major"):
            self.notes("majr", "0 1")
        with self.assertRaisesRegex(ValueError, "no scale called zzz$"):
            self.notes("zzz", "0 1")

    def test_changing_a_scale_leaves_the_scale_itself_alone(self):
        def without_the_root(notes):
            notes.pop(0)
            return notes

        self.assertEqual([h.value for h in scale_with("major", without_the_root, "0 1")(0, 1)], [2, 4])
        self.assertEqual(self.notes("major", "0 1"), [0, 2])
        with self.assertRaisesRegex(ValueError, "Did you mean major"):
            scale_with("majr", raise_degree(3), "0 1")(0, 1)

    def test_steps_must_be_whole_numbers(self):
        for steps in ("0 0.5", sine.segment(3), n("0 1")):
            with self.assertRaisesRegex(ValueError, "must be a whole number"):
                self.notes("yu", steps)
        with self.assertRaisesRegex(MiniError, "expected a number: c4"):
            self.notes("yu", "0 c4")


if __name__ == "__main__":
    unittest.main()
