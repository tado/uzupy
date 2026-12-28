import unittest
from collections import Counter
from fractions import Fraction
from math import floor

import uzupy
from uzupy import (
    Pattern, add, all, append, asap, ctrl, d1, env_l, fast, ftrigger, getnow, inv, mini, mtrigger, n, note, nudge,
    qtrigger, reset_cycles, rev, rtrigger, s, set_cycle, silence, speed, trigger, trigger_with, xfade_in,
)
from uzupy import engine as engine_module
from uzupy.engine import TICK, Clock, Engine


class FakeOutput:
    latency = 0.2

    def __init__(self):
        self.events, self.busses = [], []

    def send(self, events):
        self.events += events

    def set_busses(self, settings):
        self.busses += settings


class PlayingTest(unittest.TestCase):
    def setUp(self):
        self.time = 100.0
        self.out, self.reports = FakeOutput(), []
        self.engine = Engine(
            self.out, Clock(1.0, lambda: self.time), wall=lambda: self.time + 1000, report=self.reports.append
        )
        engine_module.use(self.engine)
        self.addCleanup(engine_module.use, None)

    def run_for(self, seconds):
        for _ in range(round(seconds / TICK)):
            self.engine.tick()
            self.time += TICK

    def played(self, key="s", since=0):
        return [(round(t - 1100, 3), v.get(key)) for t, v in self.out.events if round(t - 1100, 3) >= since]


class TriggerTest(PlayingTest):
    def first(self, transform, after):
        self.run_for(after)
        d1 << transform(n("<[0 .. 7] [8 .. 15]>").s("arpy"))
        self.run_for(5)
        return next(t for t, v in self.played("n") if v == 0)

    def test_starts_when_played(self):
        self.assertAlmostEqual(self.first(trigger, 2.3), 2.3, 3)

    def test_starts_at_the_next_cycle(self):
        self.assertEqual(self.first(qtrigger, 2.3), 3)

    def test_starts_at_a_multiple(self):
        self.assertEqual(self.first(mtrigger(4), 2.3), 4)

    def test_own_time(self):
        self.assertEqual(self.first(trigger_with(lambda t: floor(t) + 1.5), 2.3), 3.5)

    def test_starts_at_the_nearest_cycle(self):
        self.assertEqual(self.first(rtrigger, 2.6), 3)

    def test_joins_a_cycle_that_has_begun(self):
        self.run_for(2.3)
        d1 << n("0 .. 3").s("arpy").ftrigger()
        self.run_for(1)
        self.assertEqual(self.played("n")[:3], [(2.5, 2), (2.75, 3), (3, 0)])

    def test_plays_for_some_cycles_from_the_start(self):
        self.run_for(2.3)
        d1 << n("<0 1 2 3>").s("arpy").play_for(0, 2).qtrigger()
        self.run_for(5)
        self.assertEqual(self.played("n"), [(3, 0), (4, 1)])

    def test_rises_from_the_start(self):
        self.run_for(2.3)
        d1 << s("hh").gain(env_l.slow(4)).qtrigger()
        self.run_for(7)
        self.assertEqual(self.played("gain"), [(3, 0), (4, 0.25), (5, 0.5), (6, 0.75), (7, 1), (8, 1), (9, 1)])

    def test_each_pattern_keeps_its_own_start(self):
        self.run_for(1.5)
        d1 << n("<0 1 2 3 4 5 6 7>").s("old").qtrigger()
        self.run_for(1.7)
        xfade_in(1, 2) << n("<0 1 2 3 4 5 6 7>").s("new").qtrigger()
        self.run_for(2)
        first = {}
        for t, v in self.out.events:
            if v["n"] == 0:
                first.setdefault(v["s"], round(t - 1100, 3))
        self.assertEqual(first, {"old": 2, "new": 4})

    def test_without_an_engine_it_starts_at_0(self):
        self.assertEqual(repr(s("bd sn").qtrigger()), repr(s("bd sn")))


class CyclesTest(PlayingTest):
    def test_reset_cycles(self):
        d1 << n("<0 1 2 3>*4").s("arpy")
        self.run_for(1.4)
        self.assertAlmostEqual(getnow(), 1.4, 6)
        reset_cycles()
        self.run_for(1)
        events = self.out.events
        gaps = {round(b[0] - a[0], 3) for a, b in zip(events, events[1:]) if a[1]["cycle"] < b[1]["cycle"]}
        self.assertEqual(gaps, {0.25})
        after = [v for t, v in events if t > 1101.39 and v["cycle"] < 1]
        self.assertEqual([(v["cycle"], v["n"]) for v in after[:3]], [(0, 0), (0.25, 1), (0.5, 2)])

    def test_set_cycle(self):
        d1 << n("<0 1 2 3 4 5 6 7>").s("arpy")
        self.run_for(0.5)
        set_cycle(5)
        self.run_for(1.5)
        self.assertEqual([v["n"] for _, v in self.out.events], [0, 5, 6])
        self.assertAlmostEqual(self.engine.cycle(), 6.5, 1)


class RememberingTest(PlayingTest):
    def test_a_cycle_is_worked_out_once_per_tick(self):
        asked = []
        source = s("bd*4").n("0 1 2 3")
        counted = Pattern(lambda b, e: asked.append((b, e)) or source.query(b, e))
        d1 << counted.rot(1).echo(4, 1 / 16, 0.5)
        asked.clear()
        self.engine.tick()
        self.assertEqual(len(asked), len(set(asked)))

    def test_changes_are_heard_at_the_next_tick(self):
        uzupy.set_state("remembering", 1)
        d1 << s("bd*4").n("^remembering").rot(1)
        self.run_for(0.5)
        uzupy.set_state("remembering", 2)
        self.run_for(0.5)
        self.assertEqual([v["n"] for _, v in self.out.events], [1, 1, 2, 2])


class AllTest(PlayingTest):
    def test_applies_to_everything(self):
        d1 << s("bd")
        self.run_for(1)
        all(speed(2))
        self.engine.play("other", s("hh"))
        self.run_for(1)
        self.engine.once(s("cp"))
        self.assertEqual({v["s"]: v.get("speed") for _, v in self.out.events[-3:]}, {"bd": 2, "hh": 2, "cp": 2})
        all(id)
        self.run_for(1)
        self.assertNotIn("speed", self.out.events[-1][1])

    def test_moves_everything_in_time(self):
        d1 << s("bd*2").nudge("0 0.02")
        all(add(nudge(0.1)))
        self.run_for(1)
        self.assertEqual(self.played(), [(0.1, "bd"), (0.62, "bd")])

    def test_a_mistake_changes_nothing(self):
        d1 << s("bd")
        with self.assertRaises(TypeError):
            all(lambda p: p.fmap(lambda v: 3))
        self.run_for(1)
        self.assertEqual(self.reports, [])
        self.assertTrue(self.out.events)

    def test_pythons_own_all_still_works(self):
        self.assertIs(all(x > 0 for x in (1, 2)), True)
        self.assertIs(all([1, 0]), False)


class BusTest(PlayingTest):
    def test_values_change_while_the_sound_plays(self):
        d1 << s("sax").lpfbus(3, "100 200 300 400").nudge(0.01)
        self.run_for(1.9)
        self.assertEqual([v["cutoff"] for _, v in self.out.events], [3, 3])
        self.assertIsInstance(self.out.events[0][1]["cutoff"], engine_module.Bus)
        self.assertNotIn("^cutoff", self.out.events[0][1])
        # A value is sent again with every tick, so look only at where it changes.
        changes = [(round(t - 1100, 3), bus, v) for t, bus, v in self.out.busses]
        changes = [x for last, x in zip([(0, 0, 0), *changes], changes) if last[2] != x[2]]
        self.assertEqual(
            changes[:5], [(0.01, 3, 100), (0.26, 3, 200), (0.51, 3, 300), (0.76, 3, 400), (1.01, 3, 100)]
        )

    def test_receiving_only(self):
        d1 << s("sax*2").lpfrecv(3)
        self.run_for(1)
        self.assertEqual(self.out.busses, [])
        self.assertEqual([v["cutoff"] for _, v in self.out.events][:2], [3, 3])

    def test_counters_move_only_with_the_sound(self):
        uzupy.set_state("bus test", 0)
        d1 << s("sax").n(uzupy.count("bus test")).squizbus(1, "1 2 3 4")
        self.run_for(2.9)
        self.assertEqual([v["n"] for _, v in self.out.events], [0, 1, 2])

    def test_controls_that_have_no_bus(self):
        for make in (lambda: uzupy.nbus(1, "0 1"), lambda: s("bd").speedbus(1, 2), lambda: uzupy.upbus(1, 2)):
            with self.assertRaisesRegex(ValueError, "cannot be sent to a bus"):
                make()
        self.assertFalse(hasattr(uzupy, "nrecv"))


class NamesTest(unittest.TestCase):
    def test_every_name_is_there_once(self):
        twice = [name for name, count in Counter(uzupy.__all__).items() if count > 1]
        self.assertEqual(twice, [])
        for name in uzupy.__all__:
            self.assertTrue(hasattr(uzupy, name), name)

    def test_common_names_of_python_stay(self):
        for name in ("range", "len", "list", "sum", "print", "min", "max", "sorted", "map", "abs", "round", "set", "id"):
            self.assertNotIn(name, uzupy.__all__)
        self.assertEqual(uzupy.engine, engine_module)

    def test_brackets_make_no_difference(self):
        want = repr(s("bd sn").jux(rev))
        self.assertEqual(repr(s("bd sn").jux(rev())), want)
        self.assertEqual(repr(s("bd sn").jux(lambda p: p.rev())), want)

    def test_id_changes_nothing(self):
        for f in (
            lambda same: s("bd sn").off(3 / 16, same),
            lambda same: s("bd sn").jux(same),
            lambda same: s("bd sn").layer(same, fast(2)),
            lambda same: s("bd sn").spreadf(same, rev),
            lambda same: s("bd sn").inside(2, same),
            lambda same: s("bd sn").sometimes(same),
            lambda same: uzupy.ur(2, "a:x", {"a": s("bd sn")}, {"x": same}),
        ):
            self.assertEqual(repr(f(id)(0, 4)), repr(f(lambda p: p)(0, 4)))
        self.assertEqual(repr(s("bd sn").superimpose(id)(0, 1)), repr(uzupy.stack(s("bd sn"), s("bd sn"))(0, 1)))

    def test_mi_ugens(self):
        value = s("plaits").engine(3).lpg(0.5, 0.2).verb(0.8, 0.5, 0.7, 0.2)(0, 1)[0].value
        self.assertEqual(value, {
            "s": "plaits", "engine": 3, "lpgdecay": 0.5, "lpgcolour": 0.2,
            "verbgain": 1, "verbwet": 0.8, "verbtime": 0.5, "verbdamp": 0.7, "verbhp": 0.2,
        })
        self.assertEqual(ctrl(engine=3)(0, 1)[0].value, {"engine": 3})
        with self.assertRaisesRegex(TypeError, "lpgdecay, lpgcolour"):
            uzupy.lpg(1)


class HelpTest(unittest.TestCase):
    def test_wrong_names(self):
        with self.assertRaisesRegex(ValueError, "Did you mean verse"):
            uzupy.ur(2, "verse vers", {"verse": s("bd")})(0, 2)
        with self.assertRaisesRegex(ValueError, "no pattern called c"):
            uzupy.inhabit({"a": s("bd")}, "a c")(0, 1)

    def test_a_piece_of_a_sample(self):
        for wrong in ("0.2:zz", "0.2:", "0.2:0.3:0.4"):
            with self.assertRaisesRegex(ValueError, r"write grain\(0.2, 0.3\)"):
                s("bev").grain(wrong)(0, 1)

    def test_lists_or_single_values(self):
        for one, two in (
            (lambda p: p.spread(fast, 1, 2), lambda p: p.spread(fast, [1, 2])),
            (lambda p: p.spreadf(rev, fast(2)), lambda p: p.spreadf([rev, fast(2)])),
            (lambda p: p.space_out(2, 1), lambda p: p.space_out([2, 1])),
            (lambda p: p.select_f(0.6, rev, fast(2)), lambda p: p.select_f(0.6, [rev, fast(2)])),
            (lambda p: uzupy.stackwith(n("0 1"), p, p.rev()), lambda p: uzupy.stackwith(n("0 1"), [p, p.rev()])),
        ):
            self.assertEqual(str(one(s("bd sn"))(0, 4)), str(two(s("bd sn"))(0, 4)))

    def test_lengths(self):
        self.assertEqual(note("0").early("q")(0, 1)[0].whole, (Fraction(-1, 4), Fraction(3, 4)))
        self.assertEqual(note("e a")(0, 1)[0].value, {"note": 4})  # in notes, e is still a note
        with self.assertRaises(uzupy.MiniError):
            s("bd").fast("2z")

    def test_small_things(self):
        self.assertEqual([h.value for h in inv("t f")(0, 1)], [False, True])
        self.assertEqual([h.value for h in inv(mini("t f", bool))(0, 1)], [False, True])
        self.assertEqual([h.value for h in append(5)("1 2")(0, 2)], [1, 2, 5])
        self.assertIs(asap, uzupy.once)
        for empty in (uzupy.randcat(), s("bd").space_out(), s("bd").linger(0), s("bd").press_by(1), s("bd").inside(0, rev)):
            self.assertEqual(empty(0, 2), silence(0, 2))


if __name__ == "__main__":
    unittest.main()
