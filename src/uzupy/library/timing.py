"""Changing when events happen."""

from __future__ import annotations

from fractions import Fraction
from math import floor
from typing import Any

from ..controls import cut, end, gain, pan, shape, speed
from ..core.pattern import (
    Hap, Pattern, _with_arg, _with_args, as_transform, numbers, pure, reify, remembered, sect, seq, silence,
    stack, to_time, unpack,
)
from ..core.signal import sine
from ..transforms import transform

# ── Speeding up and slowing down ──────────────────────


@transform
def fast_gap(pat: Pattern, n: Any) -> Pattern:
    """Speeds up each cycle n times without repeating it, so that the rest of the cycle is silent."""
    return _with_arg(n, lambda x: pat._compress(0, 1 / max(to_time(x), Fraction(1))) if x else silence)


@transform
def hurry(pat: Pattern, n: Any) -> Pattern:
    """Speeds up the pattern and the playback of the samples as well."""
    return pat.fast(n).mul(speed(n))


@transform
def fast_squeeze(pat: Pattern, n: Any) -> Pattern:
    """Like fast, but squeezes a whole cycle into each step of the argument, as in fast_squeeze("1 2")."""
    return numbers(n).squeeze_bind(pat._fast)


@transform
def slow_squeeze(pat: Pattern, n: Any) -> Pattern:
    """Like slow, but squeezes a whole cycle into each step of the argument."""
    return numbers(n).squeeze_bind(lambda x: pat._fast(1 / to_time(x)) if x else silence)


@transform
def inside(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Applies f as if the pattern were n times slower: inside(2, rev) reverses each half of the cycle."""

    def build(k):
        return as_transform(f)(pat._fast(1 / to_time(k)))._fast(k) if k else silence

    return _with_arg(n, build)


@transform
def outside(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Applies f as if the pattern were n times faster: outside(2, rev) reverses two cycles at a time."""
    return _with_arg(n, lambda k: pat.inside(1 / to_time(k), f) if k else silence)


# ── Parts of a cycle ──────────────────────────────────


@transform
def compress(pat: Pattern, start: Any, stop: Any) -> Pattern:
    """Squeezes each cycle into one part of it: compress(0.25, 0.75) leaves silence on both sides."""
    return _with_args((start, stop), pat._compress)


@transform
def zoom(pat: Pattern, start: Any, stop: Any) -> Pattern:
    """Plays only one part of each cycle, stretched to the whole cycle: zoom(0.25, 0.75)."""
    return _with_args((start, stop), pat._zoom)


@transform
def within(pat: Pattern, start: Any, stop: Any, f: Any) -> Pattern:
    """Applies f to only one part of each cycle, as in within(0, 0.5, fast(2))."""
    changed = as_transform(f)(pat)

    def build(b, e):
        b, e = to_time(b), to_time(e)
        return stack(changed.filter_when(lambda t: b <= t % 1 < e), pat.filter_when(lambda t: not b <= t % 1 < e))

    return _with_args((start, stop), build)


@transform
def stretch(pat: Pattern) -> Pattern:
    """Takes away the silence at both ends of each cycle by stretching the rest."""

    def q(b, e):
        c = Fraction(floor(b))
        spans = remembered(("stretch", pat, c), lambda: [h.span for h in pat.query(c, c + 1)])
        if not spans:
            return []
        start, stop = min(s for s, _ in spans), max(s for _, s in spans)
        return pat._zoom(start % 1, start % 1 + stop - start).query(b, e)

    return Pattern(q)._split()


@transform
def play_for(pat: Pattern, start: Any, stop: Any) -> Pattern:
    """Plays only from one cycle to another, and is silent before and after: play_for(4, 8)."""
    span = to_time(start), to_time(stop)
    return Pattern(lambda b, e: pat.query(*part) if (part := sect(span, (b, e))) is not None else [])


@transform
def revv(pat: Pattern) -> Pattern:
    """Plays the whole pattern backwards, and not each cycle on its own as rev does."""

    def flip(span):
        return span and (-span[1], -span[0])

    return Pattern(lambda b, e: [Hap(flip(h.whole), flip(h.part), h.value) for h in pat.query(-e, -b)])


# ── Shifting ──────────────────────────────────────────


@transform
def press(pat: Pattern) -> Pattern:
    """Syncopates: every event starts half its length later."""
    return pat.press_by(0.5)


@transform
def press_by(pat: Pattern, share: Any) -> Pattern:
    """Like press, but delays each event by the given share of its length."""
    return _with_arg(share, lambda x: pat.squeeze_bind(lambda v: pure(v)._compress_to(to_time(x), Fraction(1))))


@transform
def swing_by(pat: Pattern, share: Any, n: Any) -> Pattern:
    """Divides the cycle into n parts and delays the second half of each by a share of the part."""
    return pat.inside(n, lambda p: p.within(0.5, 1, lambda x: x.late(share)))


@transform
def swing(pat: Pattern, n: Any) -> Pattern:
    """Swing with n beats per cycle, as in s("hh*8").swing(4)."""
    return pat.swing_by(Fraction(1, 3), n)


@transform
def rolled(pat: Pattern) -> Pattern:
    """Plays chords like a strummed guitar, one note after another during the first quarter."""
    return pat.rolled_by(0.25)


@transform
def rolled_by(pat: Pattern, share: Any) -> Pattern:
    """Like rolled, within the given share of the chord. A negative share starts with the last note."""

    def build(x):
        x = to_time(x)

        def strum(start, stop, values):
            step = (stop - start) * abs(x) / len(values) if values else 0
            return [((start + i * step, stop), v) for i, v in enumerate(values if x > 0 else values[::-1])]

        return pat._each_chord(strum)

    return _with_arg(share if isinstance(share, (int, float, Fraction)) else numbers(share).segment(1), build)


@transform
def rolled_with(pat: Pattern, share: Any) -> Pattern:
    """The same as rolled_by."""
    return pat.rolled_by(share)


@transform
def spin(pat: Pattern, n: Any) -> Pattern:
    """Layers n copies, each shifted in time and panned to another place."""

    def build(k):
        return stack(*(pat._early(Fraction(i, k)).set(pan(i / k)) for i in range(k)))

    return _with_arg(n, lambda k: build(int(k)))


# ── Copies ────────────────────────────────────────────


@transform
def jux_by(pat: Pattern, amount: Any, f: Any) -> Pattern:
    """Like jux, but less far apart: 0 is in the middle and 1 is the same as jux."""
    middle, half = pat.add(pan(0.5)), pan(numbers(amount).div(2))
    return stack(middle.sub(half), as_transform(f)(middle.add(half)))


@transform
def jux4(pat: Pattern, f: Any) -> Pattern:
    """Like jux for 4 speakers: the pattern plays at pan 5/8 and the changed copy at pan 1/8."""
    return stack(pat.set(pan(5 / 8)), as_transform(f)(pat.set(pan(1 / 8))))


@transform
def juxcut(pat: Pattern, f: Any) -> Pattern:
    """Like jux, but each side has a cut group of its own, so that long samples do not overlap."""
    return stack(pat.set(pan(0)).set(cut(-1)), as_transform(f)(pat.set(pan(1)).set(cut(-2))))


@transform
def echo(pat: Pattern, n: Any, time: Any, feedback: Any) -> Pattern:
    """Plays n copies, each time cycles later and quieter than the one before, as in echo(4, 0.2, 0.5)."""
    return _with_arg(feedback, lambda x: pat.echo_with(n, time, lambda p: p.mul(gain(x))))


@transform
def echo_with(pat: Pattern, n: Any, time: Any, f: Any) -> Pattern:
    """Plays n copies, each time cycles later than the one before and with f applied once more."""
    f = as_transform(f)

    def build(k, t):
        out = pat
        for _ in range(int(k) - 1):
            out = stack(f(out._early(-to_time(t))), pat)
        return out

    return _with_args((n, time), build)


@transform
def ghost(pat: Pattern) -> Pattern:
    """Adds quieter copies after each event, like the ghost notes of a drummer."""
    return pat.ghost_by(0.125)


@transform
def ghost_by(pat: Pattern, time: Any) -> Pattern:
    """Like ghost, but sets how far away the copies are. Tidal's ghost'."""

    def quieter(p):
        return p.mul(speed(1.25), "both").set(end(0.2)).mul(gain(0.7), "both")

    return pat.ghost_with(time, quieter)


@transform
def ghost_with(pat: Pattern, time: Any, f: Any) -> Pattern:
    """Like ghost_by, but f says how the copies are changed."""
    f = as_transform(f)

    def build(t):
        out = pat
        for distance in (1.5, 2.5):
            out = stack(out, f(out)._early(-to_time(t) * to_time(distance)))
        return out

    return _with_arg(time, build)


# ── Weaving ───────────────────────────────────────────


def weave(cycles: Any, base: Any, *pats: Any) -> Pattern:
    """Applies one slow control pattern to several patterns, each shifted a little further.

    weave(16, pan(sine), s("bd sn cp"), s("casio casio:1")) moves both around over 16 cycles, on opposite sides.
    """
    return weave_with(cycles, base, *(lambda p, x=reify(x): x.set(p) for x in pats))


def weave_with(cycles: Any, base: Any, *fs: Any) -> Pattern:
    """Like weave, but with transforms that are applied to the base pattern."""
    cycles = to_time(cycles)
    slowed = reify(base)._fast(1 / cycles)
    parts = (as_transform(f)(slowed)._fast(cycles)._early(Fraction(i, len(fs))) for i, f in enumerate(fs))
    return stack(*parts)._fast(1 / cycles)


def interlace(first: Any, second: Any) -> Pattern:
    """Plays two patterns, and takes turns distorting one and then the other over 16 cycles."""
    return weave(16, shape(sine * 0.9), first, second)


def stackwith(base: Any, *pats: Any) -> Pattern:
    """Like weave, but the control pattern keeps its speed: stackwith(pan(sine), s("bd*4"), s("hh*8"))."""
    base, pats = reify(base), unpack(pats)
    return stack(*(reify(p).set(base._early(Fraction(i, len(pats)))) for i, p in enumerate(pats)))


def tabby(n: int, first: Any, second: Any) -> Pattern:
    """Weaves two patterns together like cloth, with n threads each way."""
    there, back = list(range(n)), list(range(n))[::-1]
    weft = [there, back] * (n // 2)
    warp = [list(row) for row in zip(*weft)]

    def woven(rows, pat, gate):
        threads = (reify(pat)._zoom(Fraction(i, n), Fraction(i + 1, n)) for row in rows for i in row)
        gate = seq(*gate)._fast(Fraction(n, 2)).every(2, Pattern.rev)
        return seq(*threads)._fast(Fraction(1, n)).combine(gate, lambda v, _: v)

    return stack(woven(warp, first, (True, silence)), woven(weft, second, (silence, True)))


__all__ = [
    "compress", "echo", "echo_with", "fast_gap", "fast_squeeze", "ghost", "ghost_by", "ghost_with", "hurry",
    "inside", "interlace", "jux4", "jux_by", "juxcut", "outside", "play_for", "press", "press_by", "revv",
    "rolled", "rolled_by", "rolled_with", "slow_squeeze", "spin", "stackwith", "stretch", "swing",
    "swing_by", "tabby", "weave", "weave_with", "within", "zoom",
]
