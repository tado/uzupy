"""Continuous signals and randomness. Like Tidal 1.10, they are sampled at the start of the query."""

from __future__ import annotations

from fractions import Fraction
from itertools import accumulate
from math import cos, floor, pi, sin, sqrt
from typing import Any, Callable

from .pattern import Hap, Pattern, _with_arg, numbers, pure, reify, silence


def signal(f: Callable[[Fraction], Any]) -> Pattern:
    """A pattern that computes its value from the time."""
    return Pattern(lambda b, e: [Hap(None, (b, e), f(b))])


sine = signal(lambda t: (sin(2 * pi * float(t % 1)) + 1) / 2)
cosine = sine._early(Fraction(-1, 4))  # as in Tidal: sine delayed by 1/4, not the mathematical cos
saw = signal(lambda t: float(t % 1))
isaw = signal(lambda t: 1 - float(t % 1))
tri = signal(lambda t: float(2 * (t % 1) if t % 1 < Fraction(1, 2) else 2 - 2 * (t % 1)))
square = signal(lambda t: 0 if t % 1 < Fraction(1, 2) else 1)

# These change only once, during cycle 0, and then stay as they are.
env_l = signal(lambda t: float(max(0, min(t, 1))))
env_lr = signal(lambda t: 1 - float(max(0, min(t, 1))))
env_eq = signal(lambda t: sqrt(sin(pi / 2 * float(max(0, min(1 - t, 1))))))
env_eq_r = signal(lambda t: sqrt(cos(pi / 2 * float(max(0, min(1 - t, 1))))))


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


def _int64(x: int) -> int:
    """Overflows like the integers in Tidal."""
    return (x + 2**63) % 2**64 - 2**63


def _scramble_bits(x: int) -> int:
    x = _int64(x ^ x << 13)
    x ^= x >> 17
    return _int64(x ^ x << 5)


def _seed(t: Fraction | float) -> int:
    return _scramble_bits(int((t / 300 - int(t / 300)) * _RANGE))


def time_to_rand(t: Fraction | float) -> float:
    """A random number from 0 to 1 determined by the time. Same values as Tidal's timeToRand."""
    return 0.5 if t == 0 else (_seed(t) % _RANGE) / _RANGE


def time_to_rands(t: Fraction | float, n: int) -> list[float]:
    """n random numbers for the same time. Tidal's timeToRands."""
    out, seed = [], _seed(t if t != 0 else 9999999.0)
    for _ in range(n):
        out.append((seed % _RANGE) / _RANGE)
        seed = _scramble_bits(seed)
    return out


rand = signal(time_to_rand)


def irand(n: Any) -> Pattern:
    """Random integers from 0 to n-1."""
    return _with_arg(n, lambda k: rand.fmap(lambda r: floor(r * k)))


def choose(*options: Any) -> Pattern:
    """Picks one of the options at random. Each option is a single value, not mini-notation.

    Like rand, this changes all the time, so say when to pick: s(choose("bd", "sn").segment(8)),
    or use it to add to a pattern: s("arpy*8").n(choose(0, 2, 7)).
    """
    return choose_by(rand, *options)


def choose_by(pat: Any, *options: Any) -> Pattern:
    """Like choose, but a pattern of numbers from 0 to 1 does the choosing: choose_by("0 0.25 0.5", "a", "b", "c", "d")."""
    if len(options) == 1 and isinstance(options[0], (list, tuple)):
        raise TypeError('give the options one by one, as in choose("bd", "sn") or choose(*names)')
    if not options:
        return silence
    return numbers(pat).fmap(lambda r: options[floor(r * len(options)) % len(options)])


def cycle_choose(*options: Any) -> Pattern:
    """Like choose, but picks once per cycle. Tidal's cycleChoose."""
    return choose(*options).segment(1)


def wchoose(*options: Any) -> Pattern:
    """Like choose, but takes (option, weight) pairs, as in wchoose(("bd", 3), ("sn", 1)).

    An option with twice the weight is picked twice as often. The weights can be patterns.
    """
    return wchoose_by(rand, *options)


def wchoose_by(pat: Any, *options: Any) -> Pattern:
    """Like wchoose, but a pattern of numbers from 0 to 1 does the choosing."""
    if not all(isinstance(o, tuple) and len(o) == 2 for o in options):
        raise TypeError('give each option with its weight, as in wchoose(("bd", 3), ("sn", 1))')
    weights = pure(())
    for _, weight in options:
        weights = weights.combine(numbers(weight), lambda ws, w: (*ws, w), "both")

    def pick(r, ws):
        bounds = list(accumulate(ws))
        return next((i for i, bound in enumerate(bounds) if bound > r * bounds[-1]), None)

    picked = numbers(pat).combine(weights, pick).filter_values(lambda i: i is not None)
    return picked.fmap(lambda i: options[i][0])


__all__ = [
    "choose", "choose_by", "cosine", "cycle_choose", "env_eq", "env_eq_r", "env_l", "env_lr", "irand", "isaw",
    "rand", "saw", "signal", "sine", "smooth", "square", "tri", "wchoose", "wchoose_by",
]
