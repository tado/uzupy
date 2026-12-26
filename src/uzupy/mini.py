"""The mini-notation parser. Turns strings like "bd(3,8) <sn cp>*2" into patterns."""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache
from math import floor
from typing import Any

from .chords import as_chord, as_modifier, chord
from .core.pattern import Pattern, euclid, pure, silence, stack, timecat, to_time
from .core.signal import rand
from .core.state import recall


class MiniError(ValueError):
    """A mistake in the mini-notation. A ^ marks the position."""

    def __init__(self, message: str, text: str, column: int):
        super().__init__(f"{message}\n  {text}\n  {' ' * column}^")
        self.short, self.text, self.column = message, text, column


_NUMBER = re.compile(r"-?\d+(\.\d+)?$")
_RATIO = re.compile(r"-?\d+%\d+$")
_NOTE = re.compile(r"([a-g])([sfn#]*)(-?\d+)?$")
_NOTE_PITCH = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL = {"s": 1, "#": 1, "f": -1, "n": 0}
_WORD = re.compile(r"-?[A-Za-z0-9](?:[A-Za-z0-9:_'&#~%-]|\.(?!\.))*")
_STATE = re.compile(r"\^([A-Za-z0-9:._-]+)")
_WORD_BEFORE_QUOTE = re.compile(_WORD.pattern.replace("'", ""))  # in notes, ' starts a chord


_LENGTH = re.compile(r"(-?)(\d+(?:\.\d+)?)?([whqestfx])$")
_LENGTHS = {"w": 1, "h": 2, "q": 4, "e": 8, "s": 16, "t": 3, "f": 5, "x": 6}


def _number(word: str) -> int | float | Fraction | None:
    if _NUMBER.match(word):
        return float(word) if "." in word else int(word)
    if _RATIO.match(word) and not word.endswith("%0"):
        return Fraction(word.replace("%", "/"))
    return None


def as_auto(word: str) -> Any:
    """A number if it looks like one, otherwise a string."""
    return word if (n := _number(word)) is None else n


def as_word(word: str) -> str:
    """Always a string (for sample names such as 808)."""
    return word


def as_number(word: str) -> Any:
    """A number, or a length such as q for 1/4 and 3e for 3/8.

    The letters are w (whole), h (half), q (quarter), e (eighth), s (sixteenth), t (third), f (fifth) and x (sixth).
    """
    if (n := _number(word)) is not None:
        return n
    if m := _LENGTH.match(word):
        return Fraction(m[2] or 1) / _LENGTHS[m[3]] * (-1 if m[1] else 1)
    raise ValueError(f"expected a number: {word}")


def as_bool(word: str) -> bool:
    """t or f, for rhythms such as struct("t f t t")."""
    if word in ("t", "true", "1"):
        return True
    if word in ("f", "false", "0"):
        return False
    raise ValueError(f"expected t or f: {word}")


def as_note(word: str) -> Any:
    """A number or a note name. As in Tidal, c5 is 0 and the default octave is 5."""
    if (n := _number(word)) is not None:
        return n
    if m := _NOTE.match(word):
        octave = int(m[3]) if m[3] else 5
        return _NOTE_PITCH[m[1]] + sum(_ACCIDENTAL[a] for a in m[2]) + (octave - 5) * 12
    raise ValueError(f"expected a number or a note name: {word}")


class _Step:
    """One step of a sequence. @3 and _ make it longer, ! repeats it."""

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
            raise self.fail(f"expected '{ch}'")
        self.pos += 1

    def new_seed(self) -> int:
        self.seed += 1
        return self.seed - 1

    # ── Sequences ─────────────────────────────────

    def parse(self) -> Pattern:
        pat = self.group("")
        if self.pos != len(self.text):
            raise self.fail(f"unexpected '{self.peek()}'")
        return pat

    def alternatives(self, close: str) -> tuple[str, list[list[_Step]]]:
        """Sequences separated by "," or "|"."""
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
                    raise self.fail("expected a number before '..'", at)
                self.spaces()
                steps[-1].pat = _enumerate(steps[-1].pat, self.step().pat, self, at)
            elif c == ".":
                self.pos += 1
                if steps:
                    feet.append(steps)
                steps = []
            elif c in "_@!":
                if not steps:
                    raise self.fail(f"expected a sound before '{c}'")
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

    # ── Steps ─────────────────────────────────────

    def step(self) -> _Step:
        pat = self.part()
        if self.convert is as_note and self.peek() == "'":
            pat = self.chord(pat)
        return _Step(pat)

    def part(self) -> Pattern:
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
                return pat

    def read_as(self, convert: Callable[[str], Any], parse: Callable[[], Any]) -> Any:
        """Reads one part of the text as something other than the rest of the pattern."""
        outer, self.convert = self.convert, convert
        try:
            return parse()
        finally:
            self.convert = outer

    def number_term(self) -> Pattern:
        return self.read_as(as_number, self.term)

    def chord(self, root: Pattern) -> Pattern:
        """As in Tidal, *2 and the like belong to the part before them, not to the whole chord."""
        parts: list[Pattern] = []
        while self.peek() == "'":
            self.pos += 1
            parts.append(self.read_as(as_modifier if parts else as_chord, self.part))
        return chord(root, *parts)

    def euclid(self, pat: Pattern) -> Pattern:
        self.pos += 1
        args = self.read_as(as_number, lambda: self.alternatives(")"))[1]
        if len(args) not in (2, 3):
            raise self.fail("expected something like (3,8) or (3,8,2)")
        self.expect(")")
        numbers = (_sequence_pattern(a)[1] for a in args)
        if self.convert is as_bool:  # as in Tidal, t(3,8) fills the gaps with f, and f(3,8) with t
            return euclid(pat, *numbers, fill=lambda on, v: v if on else not v)
        return euclid(pat, *numbers)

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
                raise self.fail("unexpected '|'")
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
        if c == "'" and self.convert is as_note:
            return pure(0)  # 'maj is short for 0'maj
        if c == "^":
            m = _STATE.match(self.text, at)
            if not m:
                raise self.fail("expected a name after '^'")
            self.pos = m.end()
            return recall(m[1], self.convert)
        word = _WORD if self.convert in (as_word, as_auto) else _WORD_BEFORE_QUOTE
        m = word.match(self.text, self.pos)
        if not m:
            raise self.fail(f"unexpected '{c}'" if c else "unexpected end of pattern")
        self.pos = m.end()
        try:
            return pure(self.convert(m[0]))
        except ValueError as e:
            raise self.fail(str(e), at) from None


def _sequence_pattern(steps: list[_Step]) -> tuple[Fraction, Pattern]:
    """(number of steps, the steps laid out over one cycle)"""
    parts = [(s.weight, s.pat) for s in steps for _ in range(s.times)]
    return sum((w for w, _ in parts), Fraction(0)), timecat(*parts)


def _enumerate(lo: Pattern, hi: Pattern, parser: _Parser, at: int) -> Pattern:
    """0 .. 7. As in Tidal, the whole range counts as one step."""

    def numbers(pair):
        a, b = pair
        if not (isinstance(a, int) and isinstance(b, int)):
            raise parser.fail("'..' needs whole numbers", at)
        run = range(a, b + 1) if a <= b else range(a, b - 1, -1)
        return timecat(*((1, pure(v)) for v in run))

    return lo.combine(hi, lambda a, b: (a, b), "both").both_bind(numbers)


@lru_cache(maxsize=2048)
def mini(text: str, convert: Callable[[str], Any] = as_auto) -> Pattern:
    """Turns a mini-notation string into a pattern.

    For a rhythm of t and f, write mini("t(3,8)", bool).
    """
    return _Parser(text, as_bool if convert is bool else convert).parse()


__all__ = ["MiniError", "mini"]
