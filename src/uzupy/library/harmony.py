"""Scales and chords. The scale function itself is in uzupy.scales, and chords such as c'maj in uzupy.chords."""

from __future__ import annotations

from ..chords import CHORDS as chord_table
from ..core.pattern import Pattern
from ..scales import SCALES as scale_table
from ..scales import get_scale, scale, to_scale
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


__all__ = [
    "arpeggiate", "arpg", "chord_list", "chord_table", "get_scale", "scale", "scale_list", "scale_table", "to_scale",
]
