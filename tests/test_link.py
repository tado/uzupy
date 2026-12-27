"""Playing in time with other apps through Ableton Link.

Nothing here uses the network, so that a session that is running nearby is not disturbed.
"""

import sys
import unittest
from fractions import Fraction
from unittest import mock

from _link import Link

from uzupy import disable_link, enable_link, getbpm, getcps, reset_cycles, s, setbpm, setcps
from uzupy import engine as engine_module
from uzupy.engine import TICK, Clock, Engine


class OfflineLink(Link):
    """Looks as if it was enabled, but never is."""

    enabled = False
    peers = 0

    def numPeers(self):
        return self.peers


class LinkTest(unittest.TestCase):
    latency = 0.2

    def setUp(self):
        self.time, self.sounds, self.reports, self.links = 0.0, [], [], []
        self.engine = Engine(self, Clock(0.5, lambda: self.time), wall=lambda: self.time, report=self.reports.append)
        engine_module.use(self.engine)
        self.addCleanup(engine_module.use, None)
        test = self

        class TestLink(OfflineLink):
            commits = 0

            def __init__(self, bpm):
                super().__init__(bpm)
                test.links.append(self)

            def clock(self):
                return mock.Mock(micros=lambda: test.micros(test.time))

            def commitAppSessionState(self, state):
                self.commits += 1
                super().commitAppSessionState(state)

        patch = mock.patch("_link.Link", TestLink)
        patch.start()
        self.addCleanup(patch.stop)

    @staticmethod
    def micros(t):
        """Link has a clock of its own."""
        return round((t + 1000) * 1e6)

    def send(self, events):
        self.sounds += [(at + self.latency, value) for at, value in events]

    def play(self, seconds):
        """Returns when each sound is heard."""
        self.sounds.clear()
        for _ in range(round(seconds / TICK)):
            self.engine.tick()
            self.time += TICK
        return [at for at, _ in self.sounds]

    def change(self, f):
        """What another app does. f is given the state of the session and the time."""
        state = self.links[-1].captureAppSessionState()
        f(state, self.micros(self.time))
        Link.commitAppSessionState(self.links[-1], state)

    def assert_on_the_beat(self):
        state = self.links[-1].captureAppSessionState()
        self.assertGreater(len(self.sounds), 2)
        for at, value in self.sounds:
            self.assertAlmostEqual(state.beatAtTime(self.micros(at), 4), value["cycle"] * 4, places=4)

    def assert_steps(self, times, step):
        for a, b in zip(times, times[1:]):
            self.assertAlmostEqual(b - a, step, places=4)

    def test_on_and_off_without_a_gap(self):
        self.engine.play(1, s("bd*4"))
        times = self.play(1.2)
        enable_link()
        self.assertTrue(self.links[0].enabled)
        times += self.play(1.6)
        self.assert_on_the_beat()
        disable_link()
        self.assertFalse(self.links[0].enabled)
        times += self.play(1.2)
        self.assertEqual(len(times), 8)
        self.assert_steps(times, 0.5)

    def test_only_one_link(self):
        enable_link()
        enable_link()
        self.assertEqual(len(self.links), 1)
        disable_link()
        disable_link()
        self.assertEqual(self.reports, ["Link is on. Looking for other apps", "Link is off"])

    def test_the_name_of_the_file_does_not_matter(self):
        """A song called link.py must not be taken for the library."""
        with mock.patch.dict(sys.modules, {"link": None}):
            enable_link()

    def test_tempo_from_others(self):
        self.engine.play(1, s("bd*4"))
        enable_link()
        self.play(1)
        self.change(lambda state, now: state.setTempo(150, now))
        self.assert_steps(self.play(2), 0.4)
        self.assert_on_the_beat()
        self.assertEqual(getbpm(), 150)
        self.assertAlmostEqual(self.sounds[-1][1]["cps"], 0.625)

    def test_tempo_for_others(self):
        self.engine.play(1, s("bd*4"))
        enable_link()
        self.play(1)
        setbpm(100)
        self.assertAlmostEqual(self.links[0].captureAppSessionState().tempo(), 100)
        self.assert_steps(self.play(2), 0.6)
        self.assert_on_the_beat()

    def test_tempo_in_a_pattern(self):
        """Only a real change is passed on, or others could never change the tempo."""
        self.engine.play(1, s("bd*4").cps("<0.625 0.5>"))
        enable_link()
        before = self.links[0].commits
        self.play(3.7)  # the first cycle takes 1.6 seconds, the second takes 2
        self.assertEqual(self.links[0].commits - before, 2 + 1)  # the third cycle has just begun
        self.assertAlmostEqual(getcps(), 0.625)

    def test_joining(self):
        """The place in the cycle changes. The music goes on at once, and nothing is played in a hurry."""
        for beats in (1.5, -1.5, 0.05, -0.05):
            with self.subTest(beats):
                self.engine.play(1, s("bd*4"))
                enable_link()
                times = self.play(1.2)
                self.change(lambda state, now: state.forceBeatAtTime(state.beatAtTime(now, 4) + beats, now, 4))
                times += self.play(2)
                self.sounds = [x for x in self.sounds if x[0] > self.time - 1.6 + self.latency]
                self.assert_on_the_beat()
                gaps = [b - a for a, b in zip(times, times[1:])]
                self.assertLess(max(gaps), 1)
                self.assertGreater(min(gaps), 0.2)
                disable_link()

    def test_another_latency(self):
        self.engine.play(1, s("bd*4"))
        enable_link()
        self.play(1)
        self.latency = 0.5
        self.play(1)  # the place in the cycle changes in here
        self.play(2)
        self.assert_on_the_beat()

    def test_counting_cycles(self):
        self.engine.play(1, s("bd*4"))
        enable_link()
        times = self.play(3)
        reset_cycles()
        self.assertEqual(self.engine._position, 0)
        self.play(2)
        self.assertEqual([value["cycle"] for _, value in self.sounds][:3], [0, 0.25, 0.5])
        self.assertLessEqual(self.sounds[0][0] - times[-1], 0.5 + 1e-4)
        self.assert_on_the_beat()

        # With other apps, the new cycle starts later, and until then the end of the one before is played.
        with mock.patch.object(self.engine.clock, "renumber", return_value=-0.75):
            reset_cycles()
        self.assertEqual(self.engine._position, Fraction(-3, 4))

    def test_limits(self):
        enable_link()
        for cps in (0, 0.05, 5):
            with self.assertRaisesRegex(ValueError, "^with Link, the tempo must be from 20 to 999 beats per minute"):
                setcps(cps)
        self.assertEqual(getcps(), 0.5)
        disable_link()
        setcps(0.05)
        with self.assertRaises(ValueError):
            enable_link()
        self.assertEqual(getcps(), 0.05)

    def test_reports(self):
        enable_link()
        self.reports.clear()
        for peers in (1, 1, 3, 0):
            self.links[0].peers = peers
            self.play(TICK)
        self.assertEqual(self.reports, [f"Link: connected to {x}" for x in ("1 other app", "3 other apps", "no other apps")])

    def test_bpm_without_link(self):
        setbpm(135)
        self.assertEqual((getcps(), getbpm()), (0.5625, 135))


if __name__ == "__main__":
    unittest.main()
