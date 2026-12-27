"""Controls for MIDI devices, and values that come in from outside."""

import socket
import time
import unittest
from fractions import Fraction
from unittest import mock

from uzupy import ctrl, ctrl_in, note, s, set_state, sine
from uzupy import inputs
from uzupy.core.state import missing, states
from uzupy.inputs import ControlInput, receive
from uzupy.outputs import osc
from uzupy.outputs.superdirt import SuperDirt


def values(pattern):
    return [hap.value for hap in pattern.query(Fraction(0), Fraction(1))]


class SendTest(unittest.TestCase):
    """The names and values are compared with those of Tidal in tests/golden."""

    def sent(self, pattern):
        output = SuperDirt()
        self.addCleanup(output._socket.close)
        return [{name: output._argument(name, v) for name, v in value.items()} for value in values(pattern)]

    def test_types(self):
        [sent] = self.sent(s("midi").note("e5").midichan(1).nrpn("300:5").prog_num(12).midicmd("start"))
        self.assertEqual(
            {name: (type(v), v) for name, v in sent.items()},
            {"s": (str, "midi"), "note": (float, 4), "midichan": (float, 1), "nrpn": (float, 300), "val": (float, 5),
             "progNum": (float, 12), "midicmd": (str, "start")},
        )

    def test_synths_with_parameters_of_the_same_name(self):
        """They are not about MIDI, so nothing may be lost. SuperCollider itself makes whole numbers for MIDI."""
        for name in ("val", "nrpn", "ccn", "ccv", "midichan", "progNum", "midibend", "miditouch", "polyTouch"):
            for value in (0.5, -1.25, Fraction(1, 4), 1e-7, 3):
                with self.subTest(name=name, value=value):
                    self.assertEqual(self.sent(s("mysynth").ctrl(**{name: value})), [{"s": "mysynth", name: value}])
            self.assertEqual([v[name] for v in self.sent(s("mysynth*2").ctrl(**{name: "0.5 1.5"}))], [0.5, 1.5])
            self.assertEqual(self.sent(ctrl(**{name: sine.segment(1)})), [{name: 0.5}])

    def test_pairs(self):
        self.assertEqual(values(s("midi").cc(74)), [{"s": "midi", "ccn": 74}])
        self.assertEqual(values(ctrl(nrpn=300, ccv=5)), [{"nrpn": 300, "ccv": 5}])
        with self.assertRaisesRegex(ValueError, "^expected two numbers, as in 74:100: a:1$"):
            values(s("midi").cc("a:1"))

    def test_no_busses(self):
        self.assertFalse(hasattr(s("midi"), "ccvbus") or hasattr(s("midi"), "nrpnrecv"))


class ReceiveTest(unittest.TestCase):
    def setUp(self):
        for names in (states, missing):
            names.clear()
            self.addCleanup(names.clear)

    def test_reading(self):
        filtered = s("bd").lpf(ctrl_in(23, 0.5).range(0, 1000))
        self.assertEqual(values(filtered), [{"s": "bd", "cutoff": 500}])
        self.assertEqual(values(s("bd").gain("^23")), [])  # silent until a value comes in
        self.assertEqual(values(note(ctrl_in("key"))), [{"note": 0}])
        receive("/ctrl", [23, 0.75])
        self.assertEqual(values(filtered), [{"s": "bd", "cutoff": 750}])
        self.assertEqual(values(s("bd").gain("^23")), [{"s": "bd", "gain": 0.75}])
        self.assertEqual(values(s("bd*2").gain("^23 1")), [{"s": "bd", "gain": 0.75}, {"s": "bd", "gain": 1}])

    def test_words_and_other_messages(self):
        receive("/ctrl", ["sound", "sn:3"])
        receive("/ctrl", ["key", "e"])
        self.assertEqual(values(s(ctrl_in("sound", "bd"))), [{"s": "sn", "n": 3}])
        self.assertEqual(values(note(ctrl_in("key"))), [{"note": 4}])
        for address, args in (("/other", ["key", 1.0]), ("/ctrl", []), ("/ctrl", ["key"]), ("/ctrl", ["key", 1.0, 2.0])):
            receive(address, args)
        self.assertEqual(values(note("^key")), [{"note": 4}])

    def test_the_same_names_as_set_state(self):
        set_state("a", "1 2")
        self.assertEqual(values(note(ctrl_in("a"))), [{"note": 1}, {"note": 2}])


class PortTest(unittest.TestCase):
    def setUp(self):
        for names in (states, missing):
            names.clear()
            self.addCleanup(names.clear)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        self.sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.addCleanup(self.sender.close)
        self.reports = []
        self.input = ControlInput(self.reports.append, self.port)
        self.addCleanup(lambda: self.input.close())

    def wait_for(self, name, value, send=None):
        """Sends again and again, since the port may not be open yet."""
        for _ in range(300):
            if send:
                self.sender.sendto(send, ("127.0.0.1", self.port))
            if name in states and values(states[name]) == [value]:
                return
            time.sleep(0.01)
        self.fail(f"{name} did not come in")

    def test_messages_and_bundles(self):
        self.input.start()
        self.wait_for("23", 0.5, osc.message("/ctrl", [23, 0.5]))
        for wrong in (b"", b"abc", b"#bundle\0", b"#bundle\0" + bytes(12), b"/ctrl\0\0\0,sT\0"):
            self.sender.sendto(wrong, ("127.0.0.1", self.port))
        inner = osc.bundle(0, [osc.message("/ctrl", ["b", 0.25])])
        self.wait_for("b", 0.25, osc.bundle(0, [osc.message("/ctrl", ["a", 1]), inner]))
        self.assertEqual(values(states["a"]), [1])
        self.assertEqual(self.reports, [])

    def test_waits_for_the_port(self):
        with mock.patch.object(inputs, "RETRY", 0.01):
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as other:
                other.bind(("127.0.0.1", self.port))
                self.input.start()
                set_state("a", 1)
                values(s("bd sn").gain("^a"))
                time.sleep(0.2)
                self.assertEqual(self.reports, [])  # nobody waits for a value from outside
                values(s("bd").lpf(ctrl_in(23, 0.5)))
                for _ in range(300):
                    if self.reports:
                        break
                    time.sleep(0.01)
                time.sleep(0.05)
            self.wait_for("23", 0.5, osc.message("/ctrl", ["23", 0.5]))
        self.assertEqual(
            self.reports,
            [f"Cannot receive a value for 23, since port {self.port} is in use. Is Tidal or another uzupy running?"],
        )


if __name__ == "__main__":
    unittest.main()
