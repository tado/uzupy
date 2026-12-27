"""Playing in time with other apps through Ableton Link.

Nothing here uses the network, so that a session that is running nearby is not disturbed.
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

from _link import Link

from uzupy import disable_link, enable_link, getbpm, getcps, reset_cycles, s, set_cycle, setbpm, setcps
from uzupy import engine as engine_module
from uzupy import live, settings
from uzupy.engine import TICK, Clock, Engine
from uzupy.settings import Settings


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
        self.start_engine()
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

        for patch in (mock.patch("_link.Link", TestLink), mock.patch.object(engine_module, "LINK_WAIT", 0)):
            patch.start()
            self.addCleanup(patch.stop)

    def start_engine(self, beats=4):
        clock = Clock(0.5, lambda: self.time, beats)
        self.engine = Engine(self, clock, wall=lambda: self.time, report=self.reports.append)
        engine_module.use(self.engine)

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

    def assert_on_the_beat(self, beats=4):
        state = self.links[-1].captureAppSessionState()
        self.assertGreater(len(self.sounds), 2)
        for at, value in self.sounds:
            self.assertAlmostEqual(state.beatAtTime(self.micros(at), beats), value["cycle"] * beats, places=4)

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

    def test_the_tempo_stays_exact(self):
        """Link rounds it, which would show as 0.5625005625."""
        enable_link()
        for cps in (0.5625, 125 / 60 / 4):
            setcps(cps)
            self.play(1)
            self.assertEqual(getcps(), cps)
        disable_link()
        self.assertEqual(getcps(), 125 / 60 / 4)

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

    def test_a_tempo_right_after_joining(self):
        """Link takes over the tempo of the others when it finds them, which takes a moment."""
        asked = []

        def others(link):
            asked.append(link)
            if len(asked) == 5:
                self.change(lambda state, now: state.setTempo(150, now))
                self.change(lambda state, now: state.forceBeatAtTime(state.beatAtTime(now, 4) + 1.5, now, 4))
            return int(len(asked) >= 5)

        self.engine.play(1, s("bd*4"))
        self.play(1.2)
        with mock.patch.object(OfflineLink, "numPeers", others), mock.patch.object(engine_module, "LINK_WAIT", 10):
            enable_link()
            self.assertEqual(getbpm(), 150)
            setbpm(100)
            self.assert_steps(self.play(2.4), 0.6)
        self.assertEqual(getbpm(), 100)
        self.assert_on_the_beat()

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

    def test_the_next_bar(self):
        """Link finds it only while others are there, so this just looks at what it is asked."""
        self.start_engine(3)
        enable_link()
        with mock.patch.object(self.engine.clock, "_link") as link:
            link.clock().micros.return_value = self.micros(self.time)
            link.numPeers.return_value = 1
            state = link.captureAppSessionState()
            state.tempo.return_value, state.beatAtTime.return_value = 90, 13.5
            set_cycle(5)
        state.requestBeatAtTime.assert_called_once_with(15, mock.ANY, 3)
        self.assertEqual(self.engine._position, 4.5)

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
        for beats, cps in ((4, 0.5625), (3, 0.75), (4.5, 0.5)):
            with self.subTest(beats):
                self.start_engine(beats)
                setbpm(135)
                self.assertEqual((getcps(), getbpm()), (cps, 135))

    def test_beats_per_cycle(self):
        """The cycles start together with the bars of an app that has as many beats in a bar."""
        for beats in (3, 3.5, 8):
            with self.subTest(beats):
                self.start_engine(beats)
                self.engine.play(1, s("bd*4"))
                times = self.play(1.2)
                enable_link()
                self.assertEqual(getcps(), 0.5)
                self.assertAlmostEqual(self.links[-1].captureAppSessionState().tempo(), 30 * beats, places=3)
                times += self.play(2)
                self.assert_steps(times, 0.5)
                self.assert_on_the_beat(beats)

                self.change(lambda state, now: state.setTempo(150, now))
                self.assert_steps(self.play(4), beats * 60 / 150 / 4)
                self.assertEqual(getbpm(), 150)
                setbpm(120)
                self.assert_steps(self.play(4), beats * 60 / 120 / 4)
                self.assertAlmostEqual(self.links[-1].captureAppSessionState().tempo(), 120, places=3)

                # Others join in the middle of a bar, and the count of cycles changes.
                self.change(lambda state, now: state.forceBeatAtTime(state.beatAtTime(now, beats) + 1.25, now, beats))
                set_cycle(16)
                self.play(6)
                self.assert_on_the_beat(beats)
                state = self.links[-1].captureAppSessionState()
                for at, value in self.sounds:
                    if value["cycle"] % 1 == 0:
                        phase = state.phaseAtTime(self.micros(at), beats)
                        self.assertAlmostEqual(min(phase, beats - phase), 0, places=4)

                disable_link()
                self.assertEqual(getbpm(), 120)
                setbpm(10)  # too slow for Link
                self.assertAlmostEqual(getcps(), 10 / 60 / beats)


class SettingsTest(unittest.TestCase):
    """[tool.uzupy] in the pyproject.toml of a folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        (self.folder / "songs").mkdir()
        here = contextlib.chdir(self.folder / "songs")
        here.__enter__()
        self.addCleanup(here.__exit__)

    def write(self, text, folder="."):
        (self.folder / folder / "pyproject.toml").write_text(text, encoding="utf-8")

    def test_settings(self):
        project = '[project]\nname = "songs"\n'
        for text, expected in (
            (project, Settings(link=False, beats_per_cycle=4)),
            (project + "[tool.uv]\npackage = false\n", Settings()),
            (project + "[tool.uzupy]\n", Settings()),
            (project + "[tool.uzupy]\nlink = true\n", Settings(link=True)),
            (project + "[tool.uzupy]\nlink = false\nbeats_per_cycle = 3\n", Settings(beats_per_cycle=3)),
            (project + "[tool.uzupy]\nbeats_per_cycle = 3.5\nlink = true\n", Settings(True, 3.5)),
        ):
            with self.subTest(text):
                self.write(text)
                self.assertEqual(settings.read(), expected)

    def test_the_nearest_file_counts(self):
        self.write("[tool.uzupy]\nlink = true\n")
        self.assertTrue(settings.read().link)
        self.write("", "songs")
        self.assertFalse(settings.read().link)

    def test_mistakes(self):
        names = "can only have the settings link and beats_per_cycle"
        number = "beats_per_cycle in .* must be a number greater than 0: "
        for text, error in (
            ('[tool.uzupy]\nlink = "yes"\n', "link in .* must be true or false: 'yes'"),
            ("[tool.uzupy]\nlinks = true\n", names),
            ("[tool]\nuzupy = true\n", names),
            ("[tool.uzupy\n", ""),
            ('[tool.uzupy]\nbeats_per_cycle = "3"\n', number + "'3'"),
            *((f"[tool.uzupy]\nbeats_per_cycle = {n}\n", number) for n in ("0", "-4", "true", "inf", "nan", "[3, 4]")),
        ):
            with self.subTest(text), self.assertRaisesRegex(ValueError, error):
                self.write(text)
                settings.read()

    def serve(self, text, code):
        """What an editor receives from uzupy in a folder with these settings. Nothing is played."""
        self.write(text)
        self.addCleanup(engine_module.use, None)
        engine_module.use(None)
        request, reply = io.StringIO(json.dumps({"id": 1, "code": code})), io.StringIO()
        with (
            mock.patch("_link.Link", OfflineLink),
            mock.patch.object(engine_module, "LINK_WAIT", 0),
            mock.patch.object(engine_module, "ControlInput"),
            mock.patch.object(engine_module, "SuperDirt", lambda: mock.Mock(spec=["send"])),
            mock.patch.object(Engine, "start"),
        ):
            live.serve(request, reply)
        return [m.get("text", m["type"]) for m in map(json.loads, reply.getvalue().splitlines())]

    def test_off_from_the_start(self):
        """As in Tidal. The engine starts only when it is needed."""
        self.assertEqual(self.serve("", "x = 1"), ["ready", "result"])
        self.assertIsNone(engine_module._engine)
        self.assertEqual(self.serve("", "print(getcps())"), ["ready", "0.5625", "result"])
        self.assertEqual(self.serve("", "enable_link()"), ["ready", "Link is on. Looking for other apps", "result"])

    def test_on_with_the_setting(self):
        """Even if the first block does not play anything."""
        on, message = "[tool.uzupy]\nlink = true\n", "Link is on. Looking for other apps"
        self.assertEqual(self.serve(on, "x = 1"), ["ready", message, "result"])
        self.assertEqual(self.serve(on, "print(getcps())"), ["ready", message, "0.5625", "result"])
        self.assertEqual(self.serve(on, "disable_link()"), ["ready", message, "Link is off", "result"])

    def test_beats_with_the_setting(self):
        three = "[tool.uzupy]\nbeats_per_cycle = 3\n"
        self.assertEqual(self.serve(three, "setbpm(120); print(getcps() * 3, getbpm())"), ["ready", "2.0 120.0", "result"])
        reply = self.serve(three + "link = true\n", "print(getcps(), getbpm())")
        self.assertEqual(reply[2:], ["0.5625 101.25", "result"])

    def test_link_that_does_not_work(self):
        """The default tempo is too fast for Link if a cycle has this many beats."""
        reply = self.serve("[tool.uzupy]\nlink = true\nbeats_per_cycle = 32\n", "print(getcps())")
        self.assertRegex(reply[1], "^Link stays off: with Link, the tempo must be from 20 to 999 beats per minute: 1080")
        self.assertEqual(reply[2:], ["0.5625", "result"])

    def test_a_mistake_is_reported_once(self):
        """At the start, since the one who has just changed the settings is waiting for a result."""
        ready, message, tempo, result = self.serve("[tool.uzupy]\nlink = 1\n", "print(getbpm())")
        self.assertRegex(message, "^The settings are not used: link in .*pyproject.toml must be true or false: 1$")
        self.assertEqual((ready, tempo, result), ("ready", "135.0", "result"))


if __name__ == "__main__":
    unittest.main()
