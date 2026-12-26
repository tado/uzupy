"""Playing patterns on top of each other."""

from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction
from typing import Any

from ..core.pattern import Pattern, _with_arg, as_transform, cat, pure, seq, silence, stack
from ..transforms import transform

overlay = stack


@transform
def layer(pat: Pattern, *fs: Any) -> Pattern:
    """Plays the results of several transforms at the same time, as in layer(rev, fast(2))."""
    return stack(*(as_transform(f)(pat) for f in fs))


@transform
def iter_back(pat: Pattern, n: Any) -> Pattern:
    """Like iter, but moves in the other direction. Tidal's iter'."""
    return _with_arg(n, lambda k: cat(*(pat._early(Fraction(-i, int(k))) for i in range(int(k)))))


def step(name: str | list[str], rhythm: str) -> Pattern:
    """A step sequencer with one character per step, as in s(step("sn", "x x 12 ")).

    x plays the sound, a digit picks its sample number, and anything else is silent.
    With a list of names, a digit picks the name and x is the first one. Tidal's step'.
    """

    def one(c):
        if c == "x":
            return pure(name if isinstance(name, str) else name[0])
        if c.isdecimal():
            return pure(f"{name}:{c}" if isinstance(name, str) else name[int(c)])
        return silence

    return seq(*map(one, rhythm))


def steps(rhythms: Mapping[str, str]) -> Pattern:
    """Several step sequencers at once, as in s(steps({"cp": "x  x x", "bd": "xxxx"}))."""
    return stack(*(step(name, rhythm) for name, rhythm in rhythms.items()))


__all__ = ["iter_back", "layer", "overlay", "step", "steps"]
