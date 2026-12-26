"""Random numbers, and changing patterns at random. The results are the same as in Tidal."""

from __future__ import annotations

from fractions import Fraction
from itertools import accumulate
from math import cos, floor, pi, sin
from typing import Any

from ..core.pattern import Hap, Pattern, _with_arg, _with_args, as_transform, numbers, sect, seq
from ..core.signal import signal, time_to_rand, time_to_rands
from ..transforms import transform


def randrun(n: Any) -> Pattern:
    """The numbers from 0 to n-1 in a new random order each cycle."""

    def build(k):
        def q(b, e):
            c = floor(b)
            order = sorted(range(k), key=time_to_rands(Fraction(c), k).__getitem__)
            steps = ((c + Fraction(i, k), c + Fraction(i + 1, k)) for i in range(k))
            return [Hap(w, p, v) for w, v in zip(steps, order) if (p := sect((b, e), w)) is not None]

        return Pattern(q)._split()

    return _with_arg(n, lambda k: build(int(k)))


# ── Perlin noise ──────────────────────────────────────


def _smoother(x: float) -> float:
    return 6.0 * x**5 - 15.0 * x**4 + 10.0 * x**3


def _perlin(x: Any) -> float:
    x, start = float(x), float(floor(x))
    a, b = time_to_rand(start), time_to_rand(start + 1)
    return a + _smoother(x - start) * (b - a)


def _perlin2(x: Any, y: Any) -> float:
    x, y = float(x), float(y)
    left, bottom = float(floor(x)), float(floor(y))
    dx, dy = x - left, y - bottom

    def corner(i, j):
        angle = 2 * pi * time_to_rand(left + i + 0.0001 * (bottom + j))
        return cos(angle) * (dx - i) + sin(angle) * (dy - j)

    sx, sy = _smoother(dx), _smoother(dy)
    lower = (1 - sx) * corner(0, 0) + sx * corner(1, 0)
    upper = (1 - sx) * corner(0, 1) + sx * corner(1, 1)
    return ((1 - sy) * lower + sy * upper + 1) / 2


perlin = signal(_perlin)


def perlin_with(pat: Any) -> Pattern:
    """Like perlin, but the pattern says where in the noise to look: perlin_with(saw * 4)."""
    return numbers(pat).fmap(_perlin)


def perlin2(pat: Any) -> Pattern:
    """Noise in two dimensions. The first is the time and the pattern gives the second."""
    return perlin2_with(signal(float), pat)


def perlin2_with(x: Any, y: Any) -> Pattern:
    """Noise in two dimensions, with a pattern for each: perlin2_with(sine * 2, cosine * 2)."""
    return numbers(x).combine(numbers(y), _perlin2, "both")


# ── Sometimes ─────────────────────────────────────────


@transform
def almost_always(pat: Pattern, f: Any) -> Pattern:
    """Applies f to a random 90% of the events."""
    return pat.sometimes_by(0.9, f)


@transform
def almost_never(pat: Pattern, f: Any) -> Pattern:
    """Applies f to a random 10% of the events."""
    return pat.sometimes_by(0.1, f)


@transform
def always(pat: Pattern, f: Any) -> Pattern:
    """Applies f. Useful to replace sometimes and the like for a moment."""
    return as_transform(f)(pat)


@transform
def never(pat: Pattern, f: Any) -> Pattern:
    """Does not apply f. Useful to replace sometimes and the like for a moment."""
    return pat


@transform
def some_cycles(pat: Pattern, f: Any) -> Pattern:
    """Like sometimes, but applies f to a random half of the cycles instead of single events."""
    return pat.some_cycles_by(0.5, f)


@transform
def some_cycles_by(pat: Pattern, amount: Any, f: Any) -> Pattern:
    """Like some_cycles, with the proportion of the cycles."""
    return _with_arg(amount, lambda x: pat.when(lambda c: time_to_rand(float(c)) < x, f))


# ── Markov chains ─────────────────────────────────────


def markov_pat(n: Any, start: Any, table: list[list[float]]) -> Pattern:
    """n steps per cycle of a Markov chain, as in markov_pat(8, 1, [[0, 1], [0.5, 0.5]]).

    Row i of the table says how likely each number is after i. Every cycle begins again with start.
    """
    bounds = [list(accumulate(row)) for row in table]

    def build(n, state):
        n = int(n)

        def q(b, e):
            c, x, out = floor(b), int(state), []
            for i in range(n):
                out.append(x)
                r = time_to_rand(c + Fraction(i + 1, n)) * bounds[x][-1]
                x = next((j for j, bound in enumerate(bounds[x]) if bound > r), bounds[x].index(bounds[x][-1]))
            return seq(*out).query(b, e)

        return Pattern(q)._split()

    return _with_args((n, start), build)


__all__ = [
    "almost_always", "almost_never", "always", "markov_pat", "never", "perlin", "perlin2", "perlin2_with",
    "perlin_with", "randrun", "some_cycles", "some_cycles_by",
]
