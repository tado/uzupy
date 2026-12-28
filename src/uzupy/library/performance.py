"""Starting a pattern when it is played.

Patterns normally follow the count of cycles since the music began, so a melody of 8 cycles comes in
somewhere in the middle. With these it starts at its beginning.
"""

from __future__ import annotations

from collections.abc import Callable
from contextvars import ContextVar
from fractions import Fraction
from math import ceil, floor
from typing import Any

from ..core.pattern import Pattern, remembering, to_time
from ..transforms import transform

_start: ContextVar[Fraction] = ContextVar("start", default=Fraction(0))


def played_at(pat: Pattern, time: Fraction) -> Pattern:
    """Tells the pattern when it was played."""

    def q(b, e):
        token = _start.set(time)
        try:
            with remembering():
                return pat.query(b, e)
        finally:
            _start.reset(token)

    return Pattern(q)


@transform
def trigger_with(pat: Pattern, f: Callable[[Fraction], Any]) -> Pattern:
    """Starts at a time worked out from the time when it is played: trigger_with(lambda t: ceil(t / 4) * 4)."""
    return Pattern(lambda b, e: pat._early(-to_time(f(_start.get()))).query(b, e))


@transform
def trigger(pat: Pattern) -> Pattern:
    """Starts right away when it is played, even in the middle of a cycle."""
    return pat.trigger_with(lambda t: t)


@transform
def qtrigger(pat: Pattern) -> Pattern:
    """Starts at the next cycle after it is played."""
    return pat.trigger_with(ceil)


@transform
def qt(pat: Pattern) -> Pattern:
    """Short for qtrigger."""
    return pat.qtrigger()


@transform
def rtrigger(pat: Pattern) -> Pattern:
    """Starts at the nearest cycle to when it is played, which can be a little earlier."""
    return pat.trigger_with(round)


@transform
def ftrigger(pat: Pattern) -> Pattern:
    """Starts at the beginning of the cycle in which it is played."""
    return pat.trigger_with(floor)


@transform
def mtrigger(pat: Pattern, n: int) -> Pattern:
    """Starts at the next cycle that can be divided by n after it is played."""
    return pat.trigger_with(lambda t: n * ceil(t / n))


@transform
def mt(pat: Pattern, n: int) -> Pattern:
    """Short for mtrigger."""
    return pat.mtrigger(n)


__all__ = ["ftrigger", "mt", "mtrigger", "qt", "qtrigger", "rtrigger", "trigger", "trigger_with"]
