"""Building whole pieces out of patterns."""

from __future__ import annotations

from collections.abc import Mapping
from math import floor
from typing import Any

from ..core.pattern import Pattern, reify, sect, stack, to_time, unpack, words
from ..lookup import look_up


def ur(cycles: Any, form: Any, pats: Mapping[str, Any], fx: Mapping[str, Any] | None = None) -> Pattern:
    """Plays named patterns in the order of another pattern that lasts the given number of cycles.

    ur(8, "[a, b]/2 a:faster", {"a": s("bd*2"), "b": s("hh*8")}, {"faster": fast(2)})

    A name after the colon applies a transform. It sees the time of its step as one cycle.
    """
    cycles, fx = to_time(cycles), fx or {}
    sped_up = {name: reify(pat)._fast(cycles) for name, pat in pats.items()}

    def part(hap):
        name, *effects = [x for x in str(hap.value).split(":") if x]
        pat = look_up(sped_up, name, "pattern")
        if not effects:
            return pat
        start, stop = hap.span
        return pat.inside(1 / (stop - start), look_up(fx, effects[0], "transform"))._early(-start)

    return words(form)._bind_haps(part)._fast(1 / cycles)


def seq_p(*parts: tuple[Any, Any, Any]) -> Pattern:
    """Plays patterns from one cycle to another, as in seq_p((0, 12, s("bd*4")), (4, 8, s("hh*8"))).

    Every pattern starts with its first cycle. Use reset_cycles() to hear the piece from the beginning.
    """

    def between(start, stop, pat):
        start, stop = to_time(start), to_time(stop)
        shifted = reify(pat)._early(-floor(start))
        return Pattern(
            lambda b, e: shifted.query(*part) if (part := sect((start, stop), (b, e))) is not None else []
        )

    return stack(*(between(*p) for p in parts))


def seq_p_loop(*parts: tuple[Any, Any, Any]) -> Pattern:
    """Like seq_p, but starts again at the end."""
    first, last = min(to_time(p[0]) for p in parts), max(to_time(p[1]) for p in parts)
    return seq_p(*parts)._early(first).time_loop(last - first)


__all__ = ["seq_p", "seq_p_loop", "ur"]
