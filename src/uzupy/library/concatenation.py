"""Playing patterns one after another."""

from __future__ import annotations

from fractions import Fraction
from math import floor
from typing import Any

from ..core.pattern import Hap, Pattern, _with_arg, cat, numbers, reify, run, seq, silence, timecat, to_time
from ..core.signal import irand, rand, wchoose_by
from ..transforms import transform

fastcat = seq


@transform
def append(pat: Pattern, other: Any) -> Pattern:
    """Plays one cycle of the pattern, then one of the other."""
    return cat(pat, other)


@transform
def fast_append(pat: Pattern, other: Any) -> Pattern:
    """Like append, but with both in one cycle."""
    return seq(pat, other)


def randcat(*pats: Any) -> Pattern:
    """Like cat, but in random order."""
    if not pats:
        return silence
    return irand(len(pats)).segment(1).both_bind(cat(*pats)._early)


def wrandcat(*pats: Any) -> Pattern:
    """Like randcat, but takes (pattern, weight) pairs. A pattern with twice the weight comes twice as often."""
    return wchoose_by(rand.segment(1), *pats).both_bind(reify)


def wedge(share: Any, first: Any, second: Any) -> Pattern:
    """Squeezes two patterns into one cycle. share is the part of the cycle that the first one gets."""
    return _with_arg(share, lambda t: timecat((t, first), (1 - to_time(t), second)))


@transform
def brak(pat: Pattern) -> Pattern:
    """Makes every other cycle sound like a breakbeat: twice as fast and a quarter of a cycle late."""
    return pat._when(lambda t: floor(t) % 2 == 1, seq(pat, silence)._early(Fraction(-1, 4)))


@transform
def flatpat(pat: Pattern) -> Pattern:
    """Plays the values of each list at the same time, as in flatpat(pure([0, 4, 7]))."""
    return Pattern(lambda b, e: [Hap(h.whole, h.part, v) for h in pat.query(b, e) for v in h.value])


def scan(n: Any) -> Pattern:
    """Counts one step further each cycle: scan(3) is "<0 [0 1] [0 1 2]>"."""
    return numbers(n).both_bind(lambda k: cat(*(run(i) for i in range(1, int(k) + 1))))


__all__ = ["append", "brak", "fast_append", "fastcat", "flatpat", "randcat", "scan", "wedge", "wrandcat"]
