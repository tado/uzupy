"""Continuous signals and randomness. Like Tidal 1.10, they are sampled at the start of the query."""

from __future__ import annotations

from fractions import Fraction
from itertools import accumulate
from math import floor, pi, sin
from typing import Any, Callable

from .pattern import Hap, Pattern, _with_arg, pure, reify, silence


def signal(f: Callable[[Fraction], Any]) -> Pattern:
    """A pattern that computes its value from the time."""
    return Pattern(lambda b, e: [Hap(None, (b, e), f(b))])


sine = signal(lambda t: (sin(2 * pi * float(t % 1)) + 1) / 2)
cosine = sine._early(Fraction(-1, 4))  # as in Tidal: sine delayed by 1/4, not the mathematical cos
saw = signal(lambda t: float(t % 1))
isaw = signal(lambda t: 1 - float(t % 1))
tri = signal(lambda t: float(2 * (t % 1) if t % 1 < Fraction(1, 2) else 2 - 2 * (t % 1)))
square = signal(lambda t: 0 if t % 1 < Fraction(1, 2) else 1)



def smooth(pat: Any) -> Pattern:
    """Glides from each number of a pattern to the next: pan(smooth("0 1 0.5 1").slow(4))."""
    pat = reify(pat)

    def at(t):
        return min(pat.query(t, t), key=lambda h: h.span, default=None)

    def q(b, e):
        middle = (b + e) / 2
        now = at(middle)
        if now is None:
            return []
        (start, stop), value = now.span, now.value
        if (following := at(stop)) is not None and stop > start:
            value += (following.value - value) * float((middle - start) / (stop - start))
        return [Hap((b, e), (b, e), value)]

    return Pattern(q)


_RANGE = 2**29


def time_to_rand(t: Fraction) -> float:
    """A random number from 0 to 1 determined by the time. Same values as Tidal's timeToRand."""
    if t == 0:
        return 0.5
    x = int((t / 300 - int(t / 300)) * _RANGE)
    x ^= x << 13
    x ^= x >> 17
    x ^= x << 5
    return (x % _RANGE) / _RANGE


rand = signal(time_to_rand)


def irand(n: Any) -> Pattern:
    """Random integers from 0 to n-1."""
    return _with_arg(n, lambda k: rand.fmap(lambda r: floor(r * k)))


def choose(*options: Any) -> Pattern:
    """Picks one of the options at random. Each option is a single value, not mini-notation.

    Like rand, this changes all the time, so say when to pick: s(choose("bd", "sn").segment(8)),
    or use it to add to a pattern: s("arpy*8").n(choose(0, 2, 7)).
    """
    if len(options) == 1 and isinstance(options[0], (list, tuple)):
        raise TypeError('give the options one by one, as in choose("bd", "sn") or choose(*names)')
    if not options:
        return silence
    return rand.fmap(lambda r: options[floor(r * len(options))])


def cycle_choose(*options: Any) -> Pattern:
    """Like choose, but picks once per cycle. Tidal's cycleChoose."""
    return choose(*options).segment(1)


def wchoose(*options: Any) -> Pattern:
    """Like choose, but takes (option, weight) pairs, as in wchoose(("bd", 3), ("sn", 1)).

    An option with twice the weight is picked twice as often. The weights can be patterns.
    """
    if not all(isinstance(o, tuple) and len(o) == 2 for o in options):
        raise TypeError('give each option with its weight, as in wchoose(("bd", 3), ("sn", 1))')
    weights = pure(())
    for _, weight in options:
        weights = weights.combine(weight, lambda ws, w: (*ws, w), "both")

    def pick(r, ws):
        bounds = list(accumulate(ws))
        return next((i for i, bound in enumerate(bounds) if bound > r * bounds[-1]), None)

    picked = rand.combine(weights, pick).filter_values(lambda i: i is not None)
    return picked.fmap(lambda i: options[i][0])


__all__ = [
    "choose", "cosine", "cycle_choose", "irand", "isaw", "rand", "saw", "signal", "sine",
    "smooth", "square", "tri", "wchoose",
]
