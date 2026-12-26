"""Values remembered between events, and draw_line."""

import contextlib
import io
import itertools
import unittest
from fractions import Fraction

from uzupy import *  # noqa: F403
from uzupy.core.state import states
from uzupy.engine import TICK, Clock, Engine


class StateTest(unittest.TestCase):
    """The expected values are what Tidal's resolveState gives for the same patterns."""

    def setUp(self):
        states.clear()
        self.addCleanup(states.clear)
        self.time, self.events, self.reports = 0.0, [], []
        self.engine = Engine(self, Clock(1.0, lambda: self.time), wall=lambda: self.time, report=self.reports.append)

    def send(self, events):
        self.events += [value for _, value in events]

    def play(self, pattern, cycles, key="n"):
        self.events.clear()
        self.time = 0.0
        self.engine.clock = Clock(1.0, lambda: self.time)
        self.engine._position = Fraction(0)
        self.engine.hush()
        self.engine.play(1, pattern)
        while self.time < cycles - TICK / 2:
            self.engine.tick()
            self.time += TICK
        return [v[key] for v in self.events if v["cycle"] < cycles]

    def test_take(self):
        self.assertEqual(self.play(s("a(5,8)").n(take("x", [0, 1, 2])), 2), [0, 1, 2, 0, 1, 2, 0, 1, 2, 0])
        # A changed list has to wait until the old one is finished.
        self.assertEqual(self.play(s("a*5").n(take("x", [7])), 1), [1, 2, 7, 7, 7])
        self.assertEqual(self.play(s("a*3").n(take("y", itertools.count(5))), 2), [5, 6, 7, 8, 9, 10])

    def test_take_with_words(self):
        sounds = s(take("x", ["bd:3", "sn"])).segment(3).speed(take("z", (1, 2)))
        self.assertEqual(self.play(sounds, 1, "s"), ["bd", "sn", "bd"])
        self.assertEqual([(v.get("n"), v["speed"]) for v in self.events[:3]], [(3, 1), (None, 2), (3, 1)])
        self.assertEqual(self.play(s("a*3").note(take("w", ["c", "e", 7])), 1, "note"), [0, 4, 7])

    def test_count(self):
        self.assertEqual(self.play(s("a*4").n(count("h")), 2), list(range(8)))
        self.assertEqual(self.play(s("a*2").n(count("h")), 1), [8, 9])
        set_state("h", 0)
        self.assertEqual(self.play(s("a*2").n(count("h")), 1), [0, 1])
        # Transforms change the rhythm but not the order of the count.
        self.assertEqual(self.play(s("a(3,8)").n(count("i")).rev().add(n(10)), 1), [10, 11, 12])
        self.assertEqual(self.play(s("a*4").n(count_to("j", "<3 2>")), 2), [0, 1, 2, 0, 1, 0, 1, 0])

    def test_name_in_mini_notation(self):
        self.assertEqual(self.play(s("a*2").n("^h"), 1), [])
        set_state("h", "5 6 7 8")
        self.assertEqual(self.play(s("a*2").n("^h"), 1), [5, 7])
        self.assertEqual(self.play(s("a*8").note("^h [^h 1]"), 1, "note"), [5, 6, 7, 8, 5, 7, 1, 1])
        set_state("p", "c e")
        self.assertEqual(self.play(s("a*2").note("^p"), 1, "note"), [0, 4])
        self.play(s("a*4").n(count("k")), 1)
        self.assertEqual(self.play(s("a").n("^k"), 1), [states["k"]])
        with self.assertRaisesRegex(MiniError, "a name after"):
            n("^ 1")

    def test_mistakes(self):
        with self.assertRaisesRegex(TypeError, "list of values"):
            take("x", "0 1 2")
        self.play(s("a*2").n(take("x", [])), 1)
        self.assertEqual(self.reports, ['d1: ValueError: take("x", ...) needs at least one value'])


class DrawTest(unittest.TestCase):
    def drawn(self, pattern):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            draw_line(pattern)
        return out.getvalue().splitlines()

    def test_like_tidal(self):
        self.assertEqual(self.drawn("a b*2 d"), ["[11 cycles]", "|a-bbd-" * 11])
        self.assertEqual(self.drawn("a [b,c d]"), ["[15 cycles]", "|a-b-" * 15, "|..cd" * 15])
        self.assertEqual(self.drawn("a ~ <b c>"), ["[19 cycles]", "|a.b|a.c" * 9 + "|a.b"])

    def test_other_patterns(self):
        self.assertEqual(self.drawn(s("bd*2, hh*3"))[1:], ["|b--b--" * 11, "|h-h-h-" * 11])
        self.assertEqual(self.drawn("a/2 b")[1][:9], "|ab|-b|ab")
        self.assertEqual(self.drawn("a*13, b*7")[0], "[1 cycles]")
        self.assertEqual(self.drawn(silence)[1][:4], "|.|.")


if __name__ == "__main__":
    unittest.main()
