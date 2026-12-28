"""Scales and chords. The scale function itself is in uzupy.scales, and chords such as c'maj in uzupy.chords."""

from __future__ import annotations

from collections.abc import Callable
from math import floor
from typing import Any

from ..chords import CHORDS as chord_table
from ..core.pattern import Pattern, _with_arg, seq
from ..scales import SCALES as scale_table
from ..scales import get_scale, lower_degree, raise_degree, scale, scale_with, to_scale
from ..transforms import transform

scale_list = " ".join(scale_table)
chord_list = " ".join(chord_table)


@transform
def arpeggiate(pat: Pattern) -> Pattern:
    """Plays the notes of a chord one after another. The same as arp("up")."""
    return pat.arp("up")


@transform
def arpg(pat: Pattern) -> Pattern:
    """Short for arpeggiate."""
    return pat.arp("up")


@transform
def arp_with(pat: Pattern, f: Callable[[list], list]) -> Pattern:
    """Like arp, but a function puts the notes of each chord in order, as in arp_with(lambda notes: notes[::-1])."""
    return pat._spread(f)


@transform
def chromaticise_by(pat: Pattern, n: Any) -> Pattern:
    """Plays a run of semitones from each note, n steps up or with a negative n down: chromaticise_by("<2 -2>")."""

    def build(k):
        def run(v):
            steps = range(floor(abs(k) + 0.5) + 1)
            return seq(*(v + i for i in steps)) if k >= 0 else seq(*(v + k + i for i in reversed(steps)))

        return pat.squeeze_bind(run)

    return _with_arg(n, build)


__all__ = [
    "arp_with", "arpeggiate", "arpg", "chord_list", "chord_table", "chromaticise_by", "get_scale",
    "lower_degree", "raise_degree", "scale", "scale_list", "scale_table", "scale_with", "to_scale",
]
