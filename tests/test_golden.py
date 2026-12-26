"""本物の Tidal が返したイベントと 1 つずつ照合する。"""

import json
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from uzupy.mini import as_note, as_number, as_word, mini

from .golden.cases import CYCLES, EXPR, MINI, NOTES, NUMBERS

GOLDEN = json.loads((Path(__file__).parent / "golden" / "tidal.json").read_text(encoding="utf-8"))


# サイクルをまたぐイベントの「途中から」の断片だけ、Tidal と whole の表し方が違うもの。
# 始まりを含まない断片は鳴らないので、鳴るイベントだけを比べる。
ONSETS_ONLY = {"bd*1.5 sn"}


def _value(v):
    if isinstance(v, dict):
        return tuple(sorted((k, _value(x)) for k, x in v.items()))
    return v if isinstance(v, str) else round(float(v), 6)


def _span(text):
    return None if text == "-" else tuple(Fraction(x) for x in text.split(">"))


def normalize(events):
    """サイクルの境目で分かれた断片をつなぎ、分かれ方の違いを無視する。"""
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
            self.fail(f"{label}\n  uzupy だけ: {extra}\n  Tidal だけ: {missing}")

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


if __name__ == "__main__":
    unittest.main()
