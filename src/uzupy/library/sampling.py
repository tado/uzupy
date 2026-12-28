"""Cutting up samples and fitting them to the tempo."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from ..controls import begin, end, speed, unit
from ..core.pattern import Hap, Pattern, _with_arg, _with_args, cat, numbers, reify, seq, silence, to_time, unpack
from ..core.signal import irand
from ..transforms import transform


def _part(pat: Pattern, start: float, stop: float) -> Pattern:
    """Plays only a part of what each event would have played of its sample."""

    def cut(value):
        lo, hi = value.get("begin", 0.0), value.get("end", 1.0)
        return {**value, "begin": lo + start * (hi - lo), "end": lo + stop * (hi - lo)}

    return pat.fmap(cut)


@transform
def striate(pat: Pattern, n: Any) -> Pattern:
    """Cuts each sample into n parts, and plays the first part of all samples, then the second and so on."""
    return _with_arg(n, lambda k: seq(*(_part(pat, i / k, (i + 1) / k) for i in range(int(k)))))


@transform
def striate_by(pat: Pattern, n: Any, size: Any) -> Pattern:
    """Like striate, but sets the size of the parts, so that they can overlap: striate_by(32, 1/16)."""

    def build(k, size):
        slot = (1 - size) / (k - 1) if k > 1 else 0
        return seq(*(_part(pat, slot * i, slot * i + size) for i in range(int(k))))

    return _with_args((n, size), build)


@transform
def slice(pat: Pattern, n: Any, order: Any) -> Pattern:
    """Cuts samples into n parts and picks them with a pattern, as in s("bev").slice(8, "0 2 <3 5>")."""
    parts = numbers(order).combine(numbers(n), lambda i, k: {"begin": (i % k) / k, "end": (i % k) / k + 1 / k})
    return parts.set(pat)


@transform
def splice(pat: Pattern, n: Any, order: Any) -> Pattern:
    """Like slice, but changes the speed of each part so that it fills its step."""

    def build(k):
        def fitted(h):
            length = float(h.span[1] - h.span[0])
            return Hap(h.whole, h.part, {**h.value, "speed": h.value.get("speed", 1) / k / length, "unit": "c"})

        sliced = pat.slice(k, order)
        return Pattern(lambda b, e: [fitted(h) for h in sliced.query(b, e)])

    return _with_arg(n, build)


@transform
def randslice(pat: Pattern, n: Any) -> Pattern:
    """Cuts samples into n parts and plays one of them at random."""
    return _with_arg(n, lambda k: irand(k).inner_bind(lambda i: pat.set(begin(i / k)).set(end((i + 1) / k))))


@transform
def chew(pat: Pattern, n: Any, order: Any) -> Pattern:
    """Like bite, but changes the speed of the samples instead of the space between them."""

    def build(k):
        def part(h):
            i = int(h.value) % k
            faster = pat._zoom(Fraction(i, k), Fraction(i + 1, k)).mul(speed(float(1 / (h.whole[1] - h.whole[0]))))
            return faster._compress_to(*h.whole)

        steps = numbers(order)
        whole = Pattern(lambda b, e: [h for h in steps.query(b, e) if h.whole])
        return whole._bind_haps(part).div(speed(k))

    return _with_arg(n, lambda k: build(int(k)))


@transform
def splat(pat: Pattern, n: Any, other: Any) -> Pattern:
    """Squeezes a cycle of another pattern into each event, cut into n parts as with chop: splat(4, s("hh*2"))."""
    return pat.chop(n).set(reify(other).bite(1, pat.fmap(lambda _: 0)))


@transform
def loop_at(pat: Pattern, n: Any) -> Pattern:
    """Fits a sample to n cycles by changing its speed, as in s("breaks125").loop_at(1)."""
    return pat.slow(n).mul(speed(numbers(n).fmap(lambda x: 1 / x))).set(unit("c"))


@transform
def smash(pat: Pattern, n: int, *times: Any, chop: bool = False) -> Pattern:
    """Applies striate(n) and slows the result down by the next number each cycle: smash(3, 2, 3, 4).

    With chop=True it uses chop instead of striate. Tidal's smash'.
    """
    cut = pat.chop(n) if chop else pat.striate(n)
    return cat(*(cut.slow(x) for x in unpack(times))) if to_time(n) else silence


__all__ = [
    "chew", "loop_at", "randslice", "slice", "smash", "splat", "splice", "striate", "striate_by",
]
