"""ミニ記法のパーサー。"bd(3,8) <sn cp>*2" のような文字列をパターンにする。"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache
from math import floor
from typing import Any

from .core.pattern import Pattern, euclid, pure, silence, stack, timecat, to_time
from .core.signal import rand


class MiniError(ValueError):
    """ミニ記法の間違い。位置を ^ で示す。"""

    def __init__(self, message: str, text: str, column: int):
        super().__init__(f"{message}\n  {text}\n  {' ' * column}^")
        self.short, self.text, self.column = message, text, column


_NUMBER = re.compile(r"-?\d+(\.\d+)?$")
_RATIO = re.compile(r"-?\d+%\d+$")
_NOTE = re.compile(r"([a-g])([sfn#]*)(-?\d+)?$")
_NOTE_PITCH = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL = {"s": 1, "#": 1, "f": -1, "n": 0}
_WORD = re.compile(r"-?[A-Za-z0-9](?:[A-Za-z0-9:_'#~%-]|\.(?!\.))*")


def _number(word: str) -> int | float | Fraction | None:
    if _NUMBER.match(word):
        return float(word) if "." in word else int(word)
    if _RATIO.match(word) and not word.endswith("%0"):
        return Fraction(word.replace("%", "/"))
    return None


def as_auto(word: str) -> Any:
    """数値に見えれば数値、そうでなければ文字列。"""
    return word if (n := _number(word)) is None else n


def as_word(word: str) -> str:
    """常に文字列（サンプル名の 808 など）。"""
    return word


def as_number(word: str) -> Any:
    if (n := _number(word)) is None:
        raise ValueError(f"数値が必要です: {word}")
    return n


def as_note(word: str) -> Any:
    """数値か音名。Tidal と同じく c5 が 0、オクターブを省くと 5。"""
    if (n := _number(word)) is not None:
        return n
    if m := _NOTE.match(word):
        octave = int(m[3]) if m[3] else 5
        return _NOTE_PITCH[m[1]] + sum(_ACCIDENTAL[a] for a in m[2]) + (octave - 5) * 12
    raise ValueError(f"数値か音名が必要です: {word}")


class _Step:
    """並びの中の 1 要素。@3 や _ で長さ、! で繰り返しが増える。"""

    __slots__ = ("pat", "weight", "times")

    def __init__(self, pat: Pattern):
        self.pat, self.weight, self.times = pat, Fraction(1), 1


class _Parser:
    def __init__(self, text: str, convert: Callable[[str], Any]):
        self.text, self.pos, self.convert, self.seed = text, 0, convert, 0

    def fail(self, message: str, at: int | None = None) -> MiniError:
        return MiniError(message, self.text, self.pos if at is None else at)

    def peek(self, n: int = 1) -> str:
        return self.text[self.pos : self.pos + n]

    def spaces(self) -> None:
        while self.peek().isspace():
            self.pos += 1

    def expect(self, ch: str) -> None:
        self.spaces()
        if self.peek() != ch:
            raise self.fail(f"「{ch}」が必要です")
        self.pos += 1

    def new_seed(self) -> int:
        self.seed += 1
        return self.seed - 1

    # ── 並び ──────────────────────────────────────

    def parse(self) -> Pattern:
        pat = self.group("")
        if self.pos != len(self.text):
            raise self.fail(f"ここに「{self.peek()}」は書けません")
        return pat

    def alternatives(self, close: str) -> tuple[str, list[list[_Step]]]:
        """「,」か「|」で区切られた並び。"""
        seqs = [self.sequence(close)]
        sep = self.peek() if self.peek() in (",", "|") else ""
        while sep and self.peek() == sep:
            self.pos += 1
            seqs.append(self.sequence(close))
        return sep, seqs

    def group(self, close: str) -> Pattern:
        sep, seqs = self.alternatives(close)
        pats = [_sequence_pattern(s)[1] for s in seqs]
        return self.choose(pats) if sep == "|" else pats[0] if len(pats) == 1 else stack(*pats)

    def choose(self, pats: list[Pattern]) -> Pattern:
        source = rand._early(Fraction(self.new_seed(), 10000)).segment(1)
        return source.both_bind(lambda r: pats[floor(r * len(pats))])

    def sequence(self, close: str) -> list[_Step]:
        steps: list[_Step] = []
        feet: list[list[_Step]] = []
        while True:
            self.spaces()
            c = self.peek()
            if c == "" or c in ",|" or c in close:
                break
            if self.peek(2) == "..":
                at = self.pos
                self.pos += 2
                if not steps:
                    raise self.fail("「..」の前に数値が必要です", at)
                self.spaces()
                steps[-1].pat = _enumerate(steps[-1].pat, self.step().pat, self, at)
            elif c == ".":
                self.pos += 1
                if steps:
                    feet.append(steps)
                steps = []
            elif c in "_@!":
                if not steps:
                    raise self.fail(f"「{c}」の前に音が必要です")
                self.lengthen(steps[-1], c)
            else:
                steps.append(self.step())
        if feet:
            if steps:
                feet.append(steps)
            return [_Step(_sequence_pattern(f)[1]) for f in feet]
        return steps

    def lengthen(self, step: _Step, c: str) -> None:
        self.pos += 1
        m = re.compile(r"\d+(\.\d+)?").match(self.text, self.pos)
        if m:
            self.pos = m.end()
        if c == "!":
            step.times += int(float(m[0])) - 1 if m else 1
        else:
            step.weight += to_time(float(m[0])) - 1 if m else 1

    # ── 1 要素 ─────────────────────────────────────

    def step(self) -> _Step:
        pat = self.term()
        while True:
            c = self.peek()
            if c == "(":
                pat = self.euclid(pat)
            elif c in ("*", "/"):
                self.pos += 1
                factor = self.number_term()
                pat = pat.fast(factor) if c == "*" else pat.slow(factor)
            elif c == "?":
                self.pos += 1
                m = re.compile(r"\d*\.\d+").match(self.text, self.pos)
                if m:
                    self.pos = m.end()
                amount = float(m[0]) if m else 0.5
                pat = pat._keep_random(lambda r, amount=amount: r >= amount, self.new_seed())
            else:
                return _Step(pat)

    def numbers(self, parse: Callable[[], Any]) -> Any:
        """引数の部分は、音の種類に関係なく数値として読む。"""
        outer, self.convert = self.convert, as_number
        try:
            return parse()
        finally:
            self.convert = outer

    def number_term(self) -> Pattern:
        return self.numbers(self.term)

    def euclid(self, pat: Pattern) -> Pattern:
        self.pos += 1
        args = self.numbers(lambda: self.alternatives(")"))[1]
        if len(args) not in (2, 3):
            raise self.fail("(3,8) か (3,8,2) のように書きます")
        self.expect(")")
        return euclid(pat, *(_sequence_pattern(a)[1] for a in args))

    def term(self) -> Pattern:
        c, at = self.peek(), self.pos
        if c == "~" or (c == "-" and not self.peek(2)[1:].isalnum()):
            self.pos += 1
            return silence
        if c == "[":
            self.pos += 1
            pat = self.group("]")
            self.expect("]")
            return pat
        if c in ("<", "{"):
            self.pos += 1
            close = ">" if c == "<" else "}"
            sep, seqs = self.alternatives(close)
            if sep == "|":
                raise self.fail("ここに「|」は書けません")
            self.expect(close)
            sized = [_sequence_pattern(s) for s in seqs]
            steps: Any = 1 if c == "<" else sized[0][0]
            if c == "{" and self.peek() == "%":
                self.pos += 1
                steps = self.number_term()
            pats = [
                p._fast(to_time(steps) / size)
                if not isinstance(steps, Pattern)
                else steps.inner_bind(lambda n, p=p, size=size: p._fast(to_time(n) / size))
                for size, p in sized
                if size
            ]
            return stack(*pats)
        m = _WORD.match(self.text, self.pos)
        if not m:
            raise self.fail(f"ここに「{c}」は書けません" if c else "続きが必要です")
        self.pos = m.end()
        try:
            return pure(self.convert(m[0]))
        except ValueError as e:
            raise self.fail(str(e), at) from None


def _sequence_pattern(steps: list[_Step]) -> tuple[Fraction, Pattern]:
    """(ステップ数, 1 サイクルに並べたパターン)"""
    parts = [(s.weight, s.pat) for s in steps for _ in range(s.times)]
    return sum((w for w, _ in parts), Fraction(0)), timecat(*parts)


def _enumerate(lo: Pattern, hi: Pattern, parser: _Parser, at: int) -> Pattern:
    """0 .. 7。Tidal と同じく、全体で 1 ステップと数える。"""

    def numbers(pair):
        a, b = pair
        if not (isinstance(a, int) and isinstance(b, int)):
            raise parser.fail("「..」には整数が必要です", at)
        run = range(a, b + 1) if a <= b else range(a, b - 1, -1)
        return timecat(*((1, pure(v)) for v in run))

    return lo.combine(hi, lambda a, b: (a, b), "both").both_bind(numbers)


@lru_cache(maxsize=2048)
def mini(text: str, convert: Callable[[str], Any] = as_auto) -> Pattern:
    """ミニ記法の文字列をパターンにする。"""
    return _Parser(text, convert).parse()


__all__ = ["MiniError", "mini"]
