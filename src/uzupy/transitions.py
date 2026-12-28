"""Ways to change from the pattern that is playing to the next one.

    d1 << s("bd(3,8) drum*4")
    xfade(1) << s("arpy*8").n(run(8))       Tidal: xfade 1 $ s "arpy*8" # n (run 8)
    xfade_in(1, 8) << s("arpy*8")           over 8 cycles
    xfade("drums") << s("arpy*8")           for p("drums")

The first argument is the slot, as in p(1) or p("drums"). The behaviour follows Tidal 1.10.
"""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from math import cos, floor, pi, sin, sqrt
from typing import Any

from .controls import KINDS, gain
from .core.pattern import Pattern, _progress, as_transform, silence, stack, to_time
from .engine import Change, engine, p


class Transition:
    """Used as in xfade(1) << s("bd sn")."""

    def __init__(self, slot: Any, change: Change):
        self.key, self.change = p(slot).key, change

    def __lshift__(self, pattern: Any) -> None:
        engine().play(self.key, pattern, self.change)

    def __repr__(self) -> str:
        return f"<transition for {p(self.key)!r}>"


def _next_cycle(t: Fraction) -> int:
    return floor(t) + 1


# ── Fading ────────────────────────────────────────────


def xfade(slot: Any) -> Transition:
    """Crossfades the volume over 4 cycles."""
    return xfade_in(slot, 4)


def xfade_in(slot: Any, cycles: Any) -> Transition:
    """Crossfades the volume over the given number of cycles."""

    def change(now, patterns):
        done = _progress(now, cycles)
        louder = done.fmap(lambda x: sqrt(max(cos(pi / 2 * (1 - x)), 0)))
        quieter = done.fmap(lambda x: sqrt(max(sin(pi / 2 * (1 - x)), 0)))
        return stack(patterns[0].mul(gain(louder)), patterns[1].mul(gain(quieter)))

    return Transition(slot, change)


def clutch(slot: Any) -> Transition:
    """Drops more and more events of the old pattern while those of the new one appear, over 2 cycles."""
    return clutch_in(slot, 2)


def clutch_in(slot: Any, cycles: Any) -> Transition:
    """Like clutch, over the given number of cycles."""

    def change(now, patterns):
        return stack(patterns[1].fade_out_from(now, cycles), patterns[0].fade_in_from(now, cycles))

    return Transition(slot, change)


def interpolate(slot: Any) -> Transition:
    """Moves the values of the controls from the old pattern to the new one over 4 cycles."""
    return interpolate_in(slot, 4)


def interpolate_in(slot: Any, cycles: Any) -> Transition:
    """Like interpolate, over the given number of cycles.

    The rhythm is that of the new pattern, and as in Tidal it only sounds where the old one does too.
    """

    def between(values, x):
        new, old = values
        return {**old, **new, **{k: _between(k, new[k], old[k], x) for k in new.keys() & old.keys()}}

    def change(now, patterns):
        new, old = patterns[:2]
        return new.combine(old, lambda n, o: (n, o)).combine(_progress(now, cycles), between)

    return Transition(slot, change)


def _between(name: str, new: Any, old: Any, x: float) -> Any:
    if not all(isinstance(v, (int, float, Fraction)) for v in (new, old)):
        return new
    value = float(new) * x + float(old) * (1 - x)
    return floor(value) if KINDS.get(name) == "int" else value


# ── Changing at a certain time ────────────────────────


def jump(slot: Any) -> Transition:
    """Changes at once, the same as d1 << ..."""
    return jump_in(slot, 0)


def jump_in(slot: Any, cycles: Any, aligned: bool = False) -> Transition:
    """Changes after the given number of cycles.

    With aligned=True it waits for the start of a cycle as well. Tidal's jumpIn'.
    """

    def delay(now):
        return to_time(cycles) + (_next_cycle(now) - now if aligned else 0)

    return _wash(slot, delay=delay)


def jump_mod(slot: Any, n: int) -> Transition:
    """Changes at the next cycle that can be divided by n."""
    return _wash(slot, delay=lambda now: _next_cycle(now) - now + (n - 1) - floor(now) % n)


def wait(slot: Any, cycles: Any) -> Transition:
    """Stops the old pattern at once and starts the new one after the given number of cycles."""
    cycles = to_time(cycles)
    return Transition(slot, lambda now, patterns: _after(patterns[0], now + cycles))


def wait_t(transition: Transition, cycles: Any) -> Transition:
    """Pauses for the given number of cycles before another transition: wait_t(xfade_in(1, 8), 4) << ..."""
    cycles = to_time(cycles)
    return Transition(
        transition.key, lambda now, patterns: _after(transition.change(now + cycles, patterns), now + cycles)
    )


def _after(pat: Pattern, t: Fraction) -> Pattern:
    """As in Tidal, starts with the cycle that t is in."""
    return pat.filter_when(lambda start: start >= _next_cycle(t - 1))


def mortal(slot: Any, cycles: Any, release: Any) -> Transition:
    """Changes at once, but the new pattern only lives for some cycles, and then fades out: mortal(1, 4, 2) << ..."""

    def change(now, patterns):
        new, end = patterns[0], now + to_time(cycles)
        return stack(
            new.filter_when(lambda t: t < end), new.fade_out_from(end, release).filter_when(lambda t: t >= end)
        )

    return Transition(slot, change)


# ── Changing the old pattern before it goes ───────────


def wash(slot: Any, old: Any, new: Any, delay: Any, cycles_old: Any, cycles_new: Any) -> Transition:
    """Applies one transform to the old pattern and then another to the new one.

    The old pattern goes on for delay cycles, then with the transform old for cycles_old cycles.
    After that the new pattern plays, with the transform new for the first cycles_new cycles.
    """
    return _wash(slot, lambda _: as_transform(old), as_transform(new), lambda _: to_time(delay), cycles_old, cycles_new)


def wash_in(slot: Any, old: Any, cycles: Any) -> Transition:
    """Applies a transform to the old pattern for some cycles, then changes: wash_in(1, fast(2), 4) << ..."""
    return wash(slot, old, lambda x: x, 0, cycles, 0)


def anticipate(slot: Any) -> Transition:
    """Builds up tension with echoes that get closer and closer, and changes after 8 cycles."""
    return anticipate_in(slot, 8)


def anticipate_in(slot: Any, cycles: Any) -> Transition:
    """Like anticipate, over the given number of cycles."""

    def echoes(now):
        return lambda old: _progress(now, cycles).inner_bind(lambda x: _echo(old, 8, 0.2, 1 - x))

    return _wash(slot, echoes, cycles_old=cycles)


def _echo(pat: Pattern, times: int, feedback: float, step: float) -> Pattern:
    """Tidal's stut."""

    def copy(i):
        level = (times - i) / times * (1 - feedback) + feedback
        return pat.mul(gain(level))._early(-i * to_time(step))

    return stack(pat, *(copy(i) for i in range(1, times)))


def _wash(
    slot: Any,
    old: Callable[[Fraction], Callable] = lambda now: lambda x: x,
    new: Callable = lambda x: x,
    delay: Callable[[Fraction], Any] = lambda now: 0,
    cycles_old: Any = 0,
    cycles_new: Any = 0,
) -> Transition:
    def change(now, patterns):
        a = now + to_time(delay(now))
        b = a + to_time(cycles_old)
        c = b + to_time(cycles_new)
        return stack(
            patterns[1].filter_when(lambda t: t < a),
            old(now)(patterns[1]).filter_when(lambda t: a <= t < b),
            new(patterns[0]).filter_when(lambda t: b <= t < c),
            patterns[0].filter_when(lambda t: t >= c),
        )

    return Transition(slot, change)


def histpan(slot: Any, n: int) -> Transition:
    """Plays the last n patterns of the slot together, spread from left to right with the newest on the left."""

    def change(now, patterns):
        last = patterns[:n]
        return stack(*(pat.pan(i / len(last)) for i, pat in enumerate(last))) if last else silence

    return Transition(slot, change)


__all__ = [
    "anticipate", "anticipate_in", "clutch", "clutch_in", "histpan", "interpolate", "interpolate_in", "jump",
    "jump_in", "jump_mod", "mortal", "wait", "wait_t", "wash", "wash_in", "xfade", "xfade_in",
]
