"""Checks every event against what the real Tidal returned."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from uzupy.chords import CHORDS
from uzupy.mini import as_note, as_number, as_word, mini
from uzupy.scales import SCALES

from .golden.cases import CYCLES, EXPR, MINI, NOTES, NUMBERS

GOLDEN = json.loads((Path(__file__).parent / "golden" / "tidal.json").read_text(encoding="utf-8"))


# Here only the later fragments of events that cross a cycle boundary have a different whole
# than in Tidal. Fragments without the start make no sound, so only sounding events are compared.
ONSETS_ONLY = {"bd*1.5 sn"}


def _value(v):
    if isinstance(v, dict):
        return tuple(sorted((k, _value(x)) for k, x in v.items()))
    return v if isinstance(v, str) else round(float(v), 6)


def _span(text):
    return None if text == "-" else tuple(Fraction(x) for x in text.split(">"))


def normalize(events):
    """Joins fragments split at cycle boundaries, so that differences in splitting are ignored."""
    groups = {}
    for whole, part, value in events:
        groups.setdefault((whole, _value(value)), []).append(part)
    out = Counter()
    for (whole, value), parts in groups.items():
        parts.sort()
        current = list(parts[0])
        for p in parts[1:]:
            if whole is not None and p[0] == current[1]:
                current[1] = p[1]
            else:
                out[whole, tuple(current), value] += 1
                current = list(p)
        out[whole, tuple(current), value] += 1
    return out


class GoldenTest(unittest.TestCase):
    maxDiff = 1500

    def check(self, key, label, pattern):
        want = normalize((_span(w), _span(p), v) for w, p, v in GOLDEN["events"].get(key, []))
        got = normalize((h.whole, h.part, h.value) for h in pattern(0, CYCLES))
        if label in ONSETS_ONLY:
            got, want = (Counter({k: n for k, n in c.items() if k[0][0] == k[1][0]}) for c in (got, want))
        if got != want:
            extra, missing = list((got - want).items())[:3], list((want - got).items())[:3]
            self.fail(f"{label}\n  only in uzupy: {extra}\n  only in Tidal: {missing}")

    def test_mini(self):
        for name, texts, convert in (
            ("mini", MINI, as_word), ("number", NUMBERS, as_number), ("note", NOTES, as_note),
        ):
            for i, text in enumerate(texts):
                with self.subTest(text):
                    self.check(f"{name} {i}", text, mini(text, convert))

    def test_expressions(self):
        for i, (code, _, make) in enumerate(EXPR):
            with self.subTest(code):
                self.check(f"expr {i}", code, make())

    def test_tables(self):
        for key, table in (("scales", SCALES), ("chords", CHORDS)):
            self.assertEqual({name: list(notes) for name, notes in table.items()}, GOLDEN[key])


if __name__ == "__main__":
    unittest.main()
