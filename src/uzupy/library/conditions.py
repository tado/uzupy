"""Changing a pattern only at certain times or for certain events, and rhythms made of t and f."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction
from math import floor
from typing import Any

from ..core.pattern import (
    Hap, Pattern, _with_arg, _with_args, as_transform, bools, numbers, pure, reify, sect, seq, silence, stack,
    to_time, unpack, words,
)
from ..lookup import look_up
from ..transforms import transform

# ── Depending on the time ─────────────────────────────


@transform
def fold_every(pat: Pattern, ns: list[Any], f: Any) -> Pattern:
    """Applies every once for each number, as in fold_every([5, 3], rev)."""
    for n in reversed(ns):
        pat = pat.every(n, f)
    return pat


@transform
def when(pat: Pattern, test: Callable[[int], bool], f: Any) -> Pattern:
    """Applies f in the cycles whose number passes the test, as in when(lambda c: c % 4 > 1, rev)."""
    return pat._when(lambda t: test(floor(t)), as_transform(f)(pat))


@transform
def when_t(pat: Pattern, test: Callable[[Fraction], bool], f: Any) -> Pattern:
    """Applies f while the time passes the test, as in when_t(lambda t: t % 1 > 0.5, hurry(2))."""
    return pat._when(test, as_transform(f)(pat))


@transform
def whenmod(pat: Pattern, a: Any, b: Any, f: Any) -> Pattern:
    """Applies f when the remainder of the cycle divided by a is b or more: whenmod(8, 6, rev) for the last 2 of 8."""
    changed = as_transform(f)(pat)
    return _with_args((a, b), lambda a, b: pat._when(lambda t: t % to_time(a) >= b, changed))


@transform
def ifp(pat: Pattern, test: Callable[[int], bool], f: Any, g: Any) -> Pattern:
    """Applies f in the cycles whose number passes the test, and g in the others."""
    return as_transform(g)(pat)._when(lambda t: test(floor(t)), as_transform(f)(pat))


@transform
def while_(pat: Pattern, rhythm: Any, f: Any) -> Pattern:
    """Applies f while a pattern of t and f is t, as in while_("t f", fast(2)). Tidal's while."""
    return sew(rhythm, as_transform(f)(pat), pat)


# ── Depending on the sound ────────────────────────────


@transform
def fix(pat: Pattern, f: Any, test: Any) -> Pattern:
    """Applies f only to the events with certain values, as in fix(hurry(2), s("drum").n(1))."""
    return pat.contrast(f, lambda p: p, test)


@transform
def unfix(pat: Pattern, f: Any, test: Any) -> Pattern:
    """Applies f only to the events that fix would leave alone."""
    return pat.contrast(lambda p: p, f, test)


@transform
def contrast(pat: Pattern, f: Any, g: Any, test: Any) -> Pattern:
    """Applies f to the events with certain values and g to the others."""
    return pat.contrast_by(lambda want, value: want == value, f, g, test)


@transform
def contrast_by(pat: Pattern, compare: Callable[[Any, Any], bool], f: Any, g: Any, test: Any) -> Pattern:
    """Like contrast, but compares with a function. It gets the value of the test and then that of the event."""
    test = reify(test)

    def passes(hap):
        start = hap.span[0]
        return any(
            all(name in hap.value and compare(want, hap.value[name]) for name, want in t.value.items())
            for t in test.query(start, start)
        )

    def chosen(wanted):
        return Pattern(lambda b, e: [h for h in pat.query(b, e) if passes(h) is wanted])

    return stack(as_transform(f)(chosen(True)), as_transform(g)(chosen(False)))


@transform
def fix_range(pat: Pattern, f: Any, ranges: Mapping[str, tuple[Any, Any]]) -> Pattern:
    """Like fix, but with the lowest and highest value for each name: fix_range(crush(4), {"n": (3, 5)})."""
    return pat.contrast_by(lambda want, value: want[0] <= value <= want[1], f, lambda p: p, dict(ranges))


@transform
def unfix_range(pat: Pattern, f: Any, ranges: Mapping[str, tuple[Any, Any]]) -> Pattern:
    """Applies f only to the events that fix_range would leave alone."""
    return pat.contrast_range(lambda p: p, f, ranges)


@transform
def contrast_range(pat: Pattern, f: Any, g: Any, ranges: Mapping[str, tuple[Any, Any]]) -> Pattern:
    """Like contrast, but with the lowest and highest value for each name: contrast_range(f, g, {"n": (3, 5)}).

    As in Tidal, a word only matches if it is given twice, as in {"s": ("bd", "bd")}.
    """

    def matches(want, value):
        lowest, highest = want
        if any(isinstance(v, str) for v in (lowest, highest, value)):
            return lowest == value == highest
        return lowest <= value <= highest

    return pat.contrast_by(matches, f, g, dict(ranges))


# ── Choosing patterns and transforms ──────────────────


def select(pat: Any, *pats: Any) -> Pattern:
    """Picks one of several patterns with a number from 0 to 1. The last one is only picked by 1."""
    pats = [reify(p) for p in unpack(pats)]
    return numbers(pat).inner_bind(lambda x: pats[floor(max(0, min(1, x)) * (len(pats) - 1))])


@transform
def select_f(pat: Pattern, x: Any, *fs: Any) -> Pattern:
    """Picks one of several transforms with a number from 0 to 1, as in select_f("<0 0.5>", rev, fast(2))."""
    changed = [as_transform(f)(pat) for f in unpack(fs)]
    return _with_arg(x, lambda x: changed[floor(max(0, min(0.999999, x)) * len(changed))])


@transform
def pick_f(pat: Pattern, i: Any, *fs: Any) -> Pattern:
    """Picks one of several transforms by its number, as in pick_f("<0 1>", rev, fast(2))."""
    changed = [as_transform(f)(pat) for f in unpack(fs)]
    return _with_arg(i, lambda i: changed[int(i) % len(changed)])


def squeeze(pat: Any, *pats: Any) -> Pattern:
    """Picks patterns by number and squeezes a cycle of them into each step, as in squeeze("0 1*2", a, b)."""
    pats = [reify(p) for p in unpack(pats)]
    return numbers(pat).squeeze_bind(lambda i: pats[int(i) % len(pats)])


def inhabit(pats: Mapping[str, Any], pat: Any) -> Pattern:
    """Like squeeze, but picks the patterns by name, as in inhabit({"a": s("bd*2"), "b": s("sn")}, "a b a")."""
    return words(pat).squeeze_bind(lambda name: reify(look_up(pats, name, "pattern")))


def fit(per_cycle: Any, values: Sequence[Any], pat: Any) -> Pattern:
    """Picks values from a list by number, and moves on in the list each cycle: s(fit(3, ["bd", "sn", "cp"], "0 1")).

    per_cycle says how far it moves on.
    """

    def build(k):
        def picked(h):
            return values[(int(h.value) + int(k) * floor(h.part[0])) % len(values)]

        return Pattern(lambda b, e: [Hap(h.whole, h.part, picked(h)) for h in numbers(pat).query(b, e)])

    return _with_arg(per_cycle, build)


# ── Starting again ────────────────────────────────────


def _from_each(beats: Pattern, moved: Callable[[Hap], Pattern]) -> Pattern:
    """Plays a pattern during each event of another. moved gives it the time at which it should start."""

    def q(b, e):
        out = []
        for beat in beats.query(b, e):
            if beat.whole is None:
                continue
            for h in moved(beat).query(b, e):
                whole, part = h.whole and sect(beat.whole, h.whole), sect(beat.part, h.part)
                if part is not None and (whole or h.whole is None):
                    out.append(Hap(whole, part, h.value))
        return out

    return Pattern(q)


@transform
def reset(pat: Pattern, rhythm: Any) -> Pattern:
    """Starts the current cycle again at every t of a rhythm, and is silent at f: reset("t t(3,8)")."""
    return _from_each(bools(rhythm).filter_values(bool), lambda beat: pat._early(-(beat.whole[0] % 1)))


@transform
def restart(pat: Pattern, rhythm: Any) -> Pattern:
    """Like reset, but starts the whole pattern again, from its first cycle."""
    return _from_each(bools(rhythm).filter_values(bool), lambda beat: pat._early(-beat.whole[0]))


@transform
def reset_to(pat: Pattern, places: Any) -> Pattern:
    """Like reset, but numbers say where in the cycle to start each time, as in reset_to("0 0.25")."""
    return _from_each(numbers(places), lambda beat: pat._early(to_time(beat.value) - beat.whole[0] % 1))


@transform
def restart_to(pat: Pattern, places: Any) -> Pattern:
    """Like restart, but numbers say in which cycle to start each time, as in restart_to("0 <1 2.5>")."""
    return _from_each(numbers(places), lambda beat: pat._early(to_time(beat.value) - beat.whole[0]))


@transform
def into(pat: Pattern, pieces: Any, f: Any) -> Pattern:
    """Applies f to pieces of the pattern, each looped on its own: into("t f", hurry(2)) for the first half.

    The pattern is cut at the steps of a rhythm of t and f. Pieces with f stay as they are.
    """
    f = as_transform(f)

    def piece(h):
        start, stop = h.span
        return Hap(h.whole, h.part, f(pat.ribbon(start, stop - start)) if h.value else pat)

    return Pattern(lambda b, e: [piece(h) for h in bools(pieces).query(b, e)]).inner_bind(lambda p: p)


@transform
def chunk_into(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Like chunk, but f is applied to the part as if it were a pattern of its own, as with into."""

    def build(k):
        if k == 0:
            return pat
        return pat.into(seq(True, *[False] * (k - 1)).iter_back(k), f) if k > 0 else silence

    return _with_arg(n, lambda k: build(int(k)))


# ── Rhythms of t and f ────────────────────────────────


@transform
def mask(pat: Pattern, rhythm: Any) -> Pattern:
    """Silences the pattern where a rhythm of t and f is f. Unlike struct, it keeps its own rhythm."""
    return pat.combine(bools(rhythm).filter_values(bool), lambda v, _: v)


@transform
def substruct(pat: Pattern, rhythm: Any) -> Pattern:
    """Like struct, but squeezes a whole cycle of the pattern into each t."""

    def q(b, e):
        beats = bools(rhythm).filter_values(bool).query(b, e)
        return [h for beat in beats for h in pat._compress_to(*beat.span).query(*beat.part)]

    return Pattern(q)


def sew(rhythm: Any, first: Any, second: Any) -> Pattern:
    """Switches between two patterns: the first plays while the rhythm is t, and the second while it is f."""
    first, second = reify(first), reify(second)
    return bools(rhythm).inner_bind(lambda on: first if on else second)


def stitch(rhythm: Any, first: Any, second: Any) -> Pattern:
    """Like sew, but the steps of the rhythm become the events, as in struct."""
    return stack(reify(first).struct(rhythm), reify(second).struct(inv(rhythm)))


def inv(rhythm: Any) -> Pattern:
    """Swaps t and f."""
    return bools(rhythm).fmap(lambda on: not on)


@transform
def euclid_inv(pat: Pattern, k: Any, n: Any, rotation: Any = 0) -> Pattern:
    """Like euclid, but plays the steps in between."""
    return _with_arg(k, lambda k: pat.euclid(-k, n, rotation))


@transform
def euclid_full(pat: Pattern, k: Any, n: Any, other: Any, rotation: Any = 0) -> Pattern:
    """Like euclid, but another pattern plays the steps in between: s("bd").euclid_full(3, 8, s("hh"))."""
    return stack(pat.euclid(k, n, rotation), reify(other).euclid_inv(k, n, rotation))


@transform
def beat(pat: Pattern, steps: Any, n: Any) -> Pattern:
    """Divides the cycle into n steps and plays the pattern at some of them, as in s("bd").beat("0,7,10", 16)."""

    def build(step, n):
        n = to_time(n)
        start = to_time(step) % n
        stop = min((start + 1) / n, Fraction(1))
        return pat.inner_bind(lambda v: pure(v)._compress(start / n, stop))

    return _with_args((steps, n), build)


def _bits(n: int, number: int) -> list[bool]:
    return [bool(number >> i & 1) for i in reversed(range(n))]


def binary(pat: Any) -> Pattern:
    """The 8 binary digits of a number as a rhythm: struct(binary(146)) is struct("t f f t f f t f")."""
    return binary_n(8, pat)


def binary_n(n: Any, pat: Any) -> Pattern:
    """Like binary, with n digits."""
    return _with_arg(n, lambda k: numbers(pat).squeeze_bind(lambda x: seq(*_bits(int(k), int(x)))))


def ascii(pat: Any) -> Pattern:
    """The letters of a word as a rhythm, 8 steps for each: struct(ascii("abc"))."""
    return words(pat).squeeze_bind(lambda word: seq(*(bit for c in word for bit in _bits(8, ord(c)))))


def necklace(per_cycle: Any, *lengths: int) -> Pattern:
    """A rhythm given by the distances between its beats, with a number of steps per cycle: necklace(12, 4, 2)."""
    lengths = unpack(lengths)
    steps = (i == 0 for length in lengths for i in range(length))
    return seq(*steps)._fast(to_time(per_cycle) / sum(lengths))


__all__ = [
    "ascii", "beat", "binary", "binary_n", "chunk_into", "contrast", "contrast_by", "contrast_range",
    "euclid_full", "euclid_inv", "fit", "fix", "fix_range", "fold_every", "ifp", "inhabit", "into", "inv",
    "mask", "necklace", "pick_f", "reset", "reset_to", "restart", "restart_to", "select", "select_f", "sew",
    "squeeze", "stitch", "substruct", "unfix", "unfix_range", "when", "when_t", "whenmod", "while_",
]
