"""Continuous signals and randomness. Like Tidal 1.10, they are sampled at the start of the query."""

from __future__ import annotations

from fractions import Fraction
from math import floor, pi, sin
from typing import Any, Callable

from .pattern import Hap, Pattern, _with_arg


def signal(f: Callable[[Fraction], Any]) -> Pattern:
    """A pattern that computes its value from the time."""
    return Pattern(lambda b, e: [Hap(None, (b, e), f(b))])


sine = signal(lambda t: (sin(2 * pi * float(t % 1)) + 1) / 2)
cosine = sine._early(Fraction(-1, 4))  # as in Tidal: sine delayed by 1/4, not the mathematical cos
saw = signal(lambda t: float(t % 1))
isaw = signal(lambda t: 1 - float(t % 1))
tri = signal(lambda t: float(2 * (t % 1) if t % 1 < Fraction(1, 2) else 2 - 2 * (t % 1)))
square = signal(lambda t: 0 if t % 1 < Fraction(1, 2) else 1)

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


__all__ = ["cosine", "irand", "isaw", "rand", "saw", "signal", "sine", "square", "tri"]
