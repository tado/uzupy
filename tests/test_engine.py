import json
import queue
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from uzupy import add, cps, hush, jump_in, note, p, pure, s, saw, silence, xfade_in  # noqa: F401
from uzupy import engine as engine_module
from uzupy.engine import TICK, Clock, Engine
from uzupy.outputs import osc
from uzupy.outputs.superdirt import Bus, SuperDirt


def decode(data):
    """Turns an OSC bundle back into (Unix time, [(address, dict of values)])."""

    def string(i):
        end = data.index(b"\0", i)
        return data[i:end].decode(), end + 4 - end % 4

    assert data[:8] == b"#bundle\0"
    sec, frac = struct.unpack(">II", data[8:16])
    messages, i = [], 16
    while i < len(data):
        i += 4
        address, i = string(i)
        tags, i = string(i)
        args = []
        for tag in tags[1:]:
            if tag == "s":
                value, i = string(i)
            else:
                value, i = struct.unpack(">" + tag, data[i : i + 4])[0], i + 4
            args.append(value)
        messages.append((address, dict(zip(args[::2], args[1::2]))))
    return sec - 2_208_988_800 + frac / 2**32, messages


class FakeOutput:
    def __init__(self):
        self.events = []

    def send(self, events):
        self.events += events


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.time = 100.0
        self.out, self.reports = FakeOutput(), []
        self.engine = Engine(
            self.out, Clock(1.0, lambda: self.time), wall=lambda: self.time + 1000, report=self.reports.append
        )

    def run_for(self, seconds):
        for _ in range(round(seconds / TICK)):
            self.engine.tick()
            self.time += TICK

    def played(self, key="s"):
        return [(round(t - 1100, 6), v[key]) for t, v in self.out.events]

    def test_times_and_values(self):
        self.engine.play(2, s("bd sn").gain(0.8))
        self.run_for(2)
        self.assertEqual(self.played(), [(0, "bd"), (0.5, "sn"), (1, "bd"), (1.5, "sn"), (2, "bd")][: len(self.out.events)])
        self.assertGreaterEqual(len(self.out.events), 4)
        value = self.out.events[1][1]
        self.assertEqual(value, {"cps": 1.0, "cycle": 0.5, "delta": 0.5, "orbit": 1, "s": "sn", "gain": 0.8})

    def test_every_event_once_with_uneven_ticks(self):
        self.engine.play(1, s("hh*16"))
        for step in (0.05, 0.013, 0.09, 0.05, 0.071) * 12:
            self.engine.tick()
            self.time += step
        times = [t for t, _ in self.played()]
        self.assertEqual(times, [round(i / 16, 6) for i in range(len(times))])

    def test_replace_keeps_others_playing(self):
        self.engine.play(1, s("bd*4"))
        self.engine.play(2, s("hh*8"))
        self.run_for(1)
        self.engine.play(2, s("cp*8"))
        self.run_for(1)
        self.assertEqual([t for t, x in self.played() if x == "bd"][:8], [i / 4 for i in range(8)])
        others = [x for _, x in self.played() if x != "bd"]
        self.assertEqual(others, sorted(others, key=["hh", "cp"].index))

    def test_bad_pattern_leaves_old_one(self):
        self.engine.play(1, s("bd*4"))
        with self.assertRaises(TypeError):
            self.engine.play(1, pure(3))
        with self.assertRaises(TypeError):
            self.engine.play(1, s("bd").note("0") + 3)
        self.run_for(1)
        self.assertEqual(len([x for _, x in self.played() if x == "bd"]), 5 if self.played()[-1][0] == 1 else 4)

    def test_error_while_playing_is_reported_once(self):
        self.engine.play(1, s("bd*4"))
        self.engine._patterns[2] = s("hh*8").fmap(lambda v: 1 / 0)
        self.run_for(1)
        self.assertEqual(len(self.reports), 1)
        self.assertIn("d2: ZeroDivisionError", self.reports[0])
        self.assertGreaterEqual(len(self.played()), 4)

    def test_tempo_change_does_not_jump(self):
        self.engine.play(1, s("bd*4"))
        self.run_for(1)
        self.engine.set_cps(2)
        self.run_for(1)
        times = [t for t, _ in self.played()]
        gaps = {round(b - a, 3) for a, b in zip(times, times[1:])}
        self.assertLessEqual(max(gaps), 0.25)
        self.assertGreaterEqual(min(gaps), 0.125)
        self.assertEqual([v["cycle"] for _, v in self.out.events], [i / 4 for i in range(len(times))])
        with self.assertRaises(ValueError):
            self.engine.set_cps(0)

    def test_skips_missed_time_after_sleep(self):
        self.engine.play(1, s("hh*16"))
        self.run_for(1)
        self.time += 60
        before = len(self.out.events)
        self.engine.tick()
        self.assertLess(len(self.out.events) - before, 3)

    def test_sends_missed_events_that_are_still_in_time(self):
        for latency, stall in [(0.2, 0.12), (0.2, 0.16), (0.2, 0.24), (0.2, 0.5), (0.2, 60), (0.05, 0.5), (1.0, 0.9)]:
            with self.subTest(latency=latency, stall=stall):
                self.setUp()
                self.out.latency = latency
                self.engine.play(1, s("hh*32"))
                self.run_for(1)
                self.time += stall - TICK  # run_for has already moved on by one tick
                back, before = self.time, len(self.out.events)
                self.run_for(1)
                cycles = [round(v["cycle"] * 32) for _, v in self.out.events]
                self.assertEqual(cycles, sorted(set(cycles)))
                in_time = [i for i in range(cycles[-1]) if 100 + i / 32 + latency > back + 0.001]
                self.assertLessEqual(set(in_time), set(cycles))
                for t, _ in self.out.events[before:]:
                    # The usual two ticks of tolerance apply when the latency is shorter than that.
                    self.assertGreater(t - 1000 + max(latency, 2 * TICK), back - 0.001)

    def test_mute_hush_nudge(self):
        self.engine.play(1, s("bd*4").nudge(0.01))
        self.run_for(0.2)
        self.assertEqual(self.played(), [(0.01, "bd")])
        self.assertNotIn("nudge", self.out.events[0][1])
        self.engine.mute(1, True)
        self.run_for(1)
        self.assertEqual(len(self.out.events), 1)
        self.engine.mute(1, False)
        self.run_for(1)
        count = len(self.out.events)
        self.assertGreater(count, 1)
        self.engine.hush()
        self.run_for(1)
        self.assertEqual(len(self.out.events), count)

    def heard(self):
        """The sounds of the next cycle."""
        self.out.events.clear()
        self.run_for(1)
        return {name for _, name in self.played()}

    def test_solo(self):
        with self.assertRaisesRegex(ValueError, "^d1 has not played anything yet$"):
            self.engine.solo(1, True)
        for key, name in ((1, "bd"), (2, "hh"), ("drums", "sn")):
            self.engine.play(key, s(f"{name}*4"))
        self.assertEqual(self.heard(), {"bd", "hh", "sn"})
        self.engine.mute(1, True)
        self.engine.solo(1, True)  # is heard even though it is muted
        self.assertEqual(self.heard(), {"bd"})
        self.engine.solo("drums", True)
        self.engine.play(3, s("cp*4"))
        self.assertEqual(self.heard(), {"bd", "sn"})
        self.engine.solo(1, False)
        self.assertEqual(self.heard(), {"sn"})
        self.engine.unsolo_all()  # d1 is still muted
        self.assertEqual(self.heard(), {"hh", "sn", "cp"})
        self.engine.mute(2, True)
        self.engine.unmute_all()
        self.assertEqual(self.heard(), {"bd", "hh", "sn", "cp"})

    def test_solo_stays_after_hush(self):
        """As in Tidal."""
        self.engine.play(1, s("bd*4"))
        self.engine.solo(1, True)
        self.engine.hush()
        self.engine.play(2, s("hh*4"))
        self.assertEqual(self.heard(), set())
        self.engine.play(1, s("cp*4"))
        self.assertEqual(self.heard(), {"cp"})

    def test_names_and_orbits(self):
        for key in (1, 12, 13, 1234, "romeo"):
            self.engine.play(key, s("bd"))
        self.engine.tick()
        self.assertEqual([v.get("orbit") for _, v in self.out.events], [0, 11, None, None, None])
        self.assertEqual([repr(p(x)) for x in (1, "1", p(16), 17, "a b")], ["<d1>", "<d1>", "<d16>", "<p(17)>", "<p('a b')>"])
        with self.assertRaises(TypeError):
            p(1.5)
        self.engine._patterns["romeo"] = s("hh*8").fmap(lambda v: 1 / 0)
        self.run_for(0.2)
        self.assertEqual(self.reports, ["p('romeo'): ZeroDivisionError: division by zero"])

    def test_once(self):
        self.run_for(0.37)
        self.engine.set_cps(0.5)
        self.engine.once(s("trump ~ cp"))
        self.assertEqual(self.played(), [(0.35, "trump"), (round(0.35 + 4 / 3, 6), "cp")])
        self.assertEqual({k: v for k, v in self.out.events[0][1].items() if k != "delta"}, {"cps": 0.5, "cycle": 0.0, "s": "trump"})
        self.run_for(3)
        self.assertEqual(len(self.out.events), 2)
        with self.assertRaises(TypeError):
            self.engine.once(pure(3))
        # The cycle is picked at random.
        self.out.events.clear()
        for _ in range(60):
            self.engine.once(s("<a b c>"))
        self.assertEqual({v["s"] for _, v in self.out.events}, {"a", "b", "c"})

    def test_panic_comes_after_everything_already_sent(self):
        before = engine_module._engine
        engine_module.use(self.engine)
        self.addCleanup(engine_module.use, before)
        self.engine.play(1, s("bd*32"))
        self.run_for(1)
        engine_module.panic()
        self.run_for(1)
        sounds = self.played()
        self.assertEqual([name for _, name in sounds].count("superpanic"), 1)
        self.assertEqual(max(sounds)[1], "superpanic")

    def test_tempo_in_a_pattern(self):
        self.engine.play(1, s("bd*4").cps("<1 2 0.5>"))
        self.engine.play(2, s("hh*8"))
        self.run_for(6)
        for name, step in (("bd", 4), ("hh", 8)):
            sent = [(t - 1100, v) for t, v in self.out.events if v["s"] == name]
            self.assertEqual([v["cycle"] for _, v in sent], [i / step for i in range(len(sent))])
            self.assertGreater(sent[-1][1]["cycle"], 4)
            for (t0, v0), (t1, _) in zip(sent, sent[1:]):
                tempo = (1, 2, 0.5)[int(v0["cycle"]) % 3]
                self.assertAlmostEqual(t1 - t0, 1 / step / tempo, places=6)
                self.assertAlmostEqual(v0["delta"], 1 / step / tempo, places=6)
        self.assertEqual(self.reports, [])

    def test_tempo_alone_makes_no_sound(self):
        self.engine.play(1, s("bd*4"))
        self.engine.play(2, cps(saw.slow(8) + 0.5).segment(16))
        self.run_for(4)
        self.assertEqual({v["s"] for _, v in self.out.events}, {"bd"})
        times = [t for t, _ in self.played()]
        gaps = [b - a for a, b in zip(times, times[1:])]
        self.assertEqual(gaps, sorted(gaps, reverse=True))
        self.engine.play(2, silence)
        self.engine.once(cps(3))
        self.assertEqual(self.engine.clock.cps, 3)
        self.engine.play(2, s("hh*8").cps(0))
        self.run_for(1)
        self.assertEqual(self.reports, ["d2: ValueError: the tempo must be greater than 0"])
        self.assertEqual(self.engine.clock.cps, 3)

    def test_transitions(self):
        self.engine.play(1, s("bd*4"))
        self.run_for(1.5)
        change = jump_in(1, 2, aligned=True).change
        self.engine.play(1, s("hh*4"), change)
        self.run_for(4)
        names = {}
        for t, name in self.played():
            names.setdefault(int(t), set()).add(name)
        self.assertEqual([names[i] for i in range(5)], [{"bd"}] * 4 + [{"hh"}])
        self.assertEqual(self.engine.clock.cps, 1)

        # A new transition starts from the pattern as it was written, not from the end of the last one.
        self.out.events.clear()
        start = self.time - 100
        self.engine.play(1, s("cp*4"), xfade_in(1, 4).change)
        self.run_for(5)
        levels = {name: [(t, v["gain"]) for t, v in self.out.events if v["s"] == name] for name in ("hh", "cp")}
        for name, rising in (("hh", False), ("cp", True)):
            gains = [g for _, g in levels[name]]
            self.assertEqual(gains, sorted(gains, reverse=not rising))
        for (t, quiet), (_, loud) in zip(levels["hh"], levels["cp"]):
            self.assertAlmostEqual(quiet**4 + loud**4, 1, places=6)
            if t - 1100 > start + 4.1:
                self.assertEqual(loud, 1)

    def test_transition_mistakes_and_empty_slots(self):
        self.engine.play(1, s("bd*4"))
        for wrong in (lambda: self.engine.play(1, s("cp"), xfade_in(1, 0).change), lambda: self.engine.play(1, pure(1), jump_in(1, 0).change)):
            with self.assertRaises((TypeError, ValueError)):
                wrong()
        self.engine.play(2, s("hh*4"), xfade_in(2, 2).change)  # from silence
        self.run_for(1)
        self.assertEqual({name for _, name in self.played()}, {"bd", "hh"})
        self.engine.hush()
        self.out.events.clear()
        self.engine.play(1, s("sn*4"), xfade_in(1, 2).change)  # hush counts as silence
        self.run_for(1)
        self.assertEqual({name for _, name in self.played()}, {"sn"})


class RealTimeTest(unittest.TestCase):
    def test_rhythm_is_even(self):
        """With the real clock, the times sent are evenly spaced."""
        out = FakeOutput()
        engine = Engine(out, Clock(1.0))
        engine.play(1, s("hh*32"))
        end = time.perf_counter() + 2
        while time.perf_counter() < end:
            engine.tick()
            time.sleep(TICK)
        cycles = [value["cycle"] for _, value in out.events]
        self.assertEqual(cycles, sorted(set(cycles)))
        # At one cycle per second, the cycle is the time an event should have. Counting the events instead
        # would go wrong when the OS makes us wait so long that the engine skips some.
        errors = sorted(t - cycle for (t, _), cycle in zip(out.events, cycles))
        # Leave out the odd moment when the OS made us wait. This is about constant jitter.
        spread = errors[len(errors) * 9 // 10] - errors[len(errors) // 10]
        self.assertLess(spread, 0.002)


class SuperDirtTest(unittest.TestCase):
    def setUp(self):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.server.bind(("127.0.0.1", 0))
        self.server.settimeout(5)
        self.addCleanup(self.server.close)
        self.port = self.server.getsockname()[1]
        self.output = SuperDirt(port=self.port)
        self.addCleanup(self.output._socket.close)

    def test_same_time_is_one_bundle(self):
        now = time.time()
        self.output.send([(now, {"s": "bd", "n": 3, "cut": 1}), (now, {"s": "sn", "orbit": 2}), (now + 1, {"s": "cp"})])
        at, messages = decode(self.server.recv(65536))
        self.assertAlmostEqual(at, now + 0.2, places=5)
        self.assertEqual(messages, [("/dirt/play", {"s": "bd", "n": 3.0, "cut": 1}), ("/dirt/play", {"s": "sn", "orbit": 2})])
        self.assertAlmostEqual(decode(self.server.recv(65536))[0], now + 1.2, places=5)

    def test_large_chords_are_split(self):
        self.output.send([(0.0, {"s": "x" * 200, "n": i}) for i in range(100)])
        count = 0
        while count < 100:
            data = self.server.recv(65536)
            self.assertLessEqual(len(data), 9216)
            count += len(decode(data)[1])
        self.assertEqual(count, 100)

    def test_osc_layout(self):
        self.assertEqual(osc.message("/a", ["bc", 1, 0.5]), b"/a\0\0,sif\0\0\0\0bc\0\0\0\0\0\x01\x3f\0\0\0")

    def test_not_running(self):
        self.assertFalse(self.output.is_running(0.05))

    def test_keeps_sending_while_superdirt_is_down(self):
        self.server.close()
        for _ in range(20):
            self.output.send([(time.time(), {"s": "bd"})])
            time.sleep(0.005)
        self.assertFalse(self.output.is_running(0.05))
        again = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.addCleanup(again.close)
        again.bind(("127.0.0.1", self.port))
        again.settimeout(5)
        self.output.send([(time.time(), {"s": "cp"})])
        self.assertEqual(decode(again.recv(65536))[1][0][1]["s"], "cp")

    def test_running(self):
        def answer():
            data, sender = self.server.recvfrom(1024)
            self.server.sendto(osc.message(data[: data.index(0)].decode() + "/reply"), sender)

        thread = threading.Thread(target=answer)
        thread.start()
        self.assertTrue(self.output.is_running(2))
        thread.join()

    def test_busses(self):
        sound_server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.addCleanup(sound_server.close)
        sound_server.bind(("127.0.0.1", 0))
        sound_server.settimeout(5)
        port = sound_server.getsockname()[1]
        self.output.server = ("127.0.0.1", port)
        # Before SuperDirt has replied, the numbers are used as they are.
        self.output._asked = time.monotonic()
        self.output.send([(1000.0, {"s": "sax", "cutoff": Bus(2)})])
        self.assertEqual(decode(self.server.recv(65536))[1][0][1]["cutoff"], "c2")
        self.output.server = ("127.0.0.1", 1)

        def answer():
            data, sender = self.server.recvfrom(1024)
            self.assertEqual(osc.parse(data), ("/dirt/handshake", []))
            reply = ["&serverHostname", "127.0.0.1", "&serverPort", port, "&controlBusIndices", 10, 11, 12]
            self.server.sendto(osc.message("/dirt/handshake/reply", reply), sender)

        thread = threading.Thread(target=answer)
        thread.start()
        self.output.find_busses(2)
        thread.join()
        self.output.send([(1000.0, {"s": "sax", "cutoff": Bus(2)})])
        self.assertEqual(decode(self.server.recv(65536))[1][0][1]["cutoff"], "c12")
        self.output.set_busses([(1000.0, 2, 300), (1000.0, 3, 0.5)])
        at, messages = decode(sound_server.recv(65536))
        self.assertAlmostEqual(at, 1000.0 + self.output.latency, 5)
        self.assertEqual(messages, [("/c_set", {12: 300.0}), ("/c_set", {10: 0.5})])

    def test_only_the_current_output_is_reported(self):
        reports = queue.Queue()
        engine = Engine(FakeOutput(), report=reports.put)
        engine._thread = threading.current_thread()  # pretend it is running
        # A closed port fails at once on some systems, so use sockets that never answer.
        silent = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        silent.bind(("127.0.0.1", 0))
        self.addCleanup(silent.close)
        for port in (self.port, silent.getsockname()[1]):
            output = SuperDirt(port=port)
            self.addCleanup(output._socket.close)
            engine.connect(output)
        self.assertIn(f":{port})", reports.get(timeout=3))
        time.sleep(0.1)
        self.assertTrue(reports.empty())


class LiveTest(unittest.TestCase):
    """Talks to a separate process the way an editor does. A fake SuperDirt receives the sound."""

    def test_blocks(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server.bind(("127.0.0.1", 0))
        server.settimeout(5)
        self.addCleanup(server.close)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        # Without Link, so that a session on the network is not disturbed.
        Path(folder.name, "pyproject.toml").write_text("[tool.uzupy]\nlink = false\n", encoding="utf-8")
        process = subprocess.Popen(
            [sys.executable, "-m", "uzupy", "--stdio"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8", cwd=folder.name,
        )
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.wait)
        self.addCleanup(process.stdin.close)
        logs = []

        def receive():
            while (data := server.recv(65536)).startswith(b"/dirt/hello"):
                pass  # connection check
            return decode(data)

        def run(code, line=1):
            process.stdin.write(json.dumps({"id": 7, "code": code, "line": line, "file": "song.py"}) + "\n")
            process.stdin.flush()
            while True:
                reply = json.loads(process.stdout.readline())
                if reply["type"] == "result":
                    self.assertEqual(reply["id"], 7)
                    return reply
                logs.append(reply.get("text", reply["type"]))

        self.assertTrue(run(f"superdirt(port={server.getsockname()[1]})")["ok"])
        self.assertTrue(run('d1 << (\n    s("bd*8")\n    # .gain(0.5)\n    .pan("0 1")\n)')["ok"])
        _, messages = receive()
        self.assertEqual(messages[0][1]["s"], "bd")

        reply = run('d1 << (\n    s("cp*8"', line=10)
        self.assertEqual((reply["ok"], reply["line"]), (False, 11))
        reply = run('d1 << (\n    s("cp*8")\n    .note("0 [3")\n)', line=20)
        self.assertEqual((reply["ok"], reply["line"]), (False, 22))
        self.assertIn("expected ']'", reply["error"])
        self.assertIn("NameError", run("d1 << foo")["error"])
        self.assertIn("no sound specified", run("d1 << mini('0 1')")["error"])
        while True:  # the previous pattern keeps playing after a mistake
            at, messages = receive()
            self.assertEqual(messages[0][1]["s"], "bd")
            if at > time.time() + 0.1:
                break

        self.assertTrue(run("kick = s('bd:3')\nprint('Grüße ♪')\nkick")["ok"])
        self.assertIn("Grüße ♪", logs)
        self.assertIn("(0>1) | s: 'bd', n: 3", logs)
        self.assertTrue(run("    d2 << kick")["ok"])
        self.assertTrue(run('p("drums") << s("cp*8")\nxfade_in("drums", 2) << s("arpy*8").n(count("steps"))\nonce << s("trump")')["ok"])
        self.assertTrue(run('draw_line("a b*2 d")')["ok"])
        self.assertTrue(any(line.startswith("|a-bbd-|a-bbd-") for line in logs))
        self.assertTrue(run("hush()\npanic()")["ok"])


if __name__ == "__main__":
    unittest.main()
