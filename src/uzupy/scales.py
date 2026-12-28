"""Scales. The names and notes are the same as in Tidal 1.10."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction
from typing import Any

from .core.pattern import Pattern, numbers, silence, words
from .lookup import look_up

# Semitones from the root. A few scales use quarter tones.
SCALES: dict[str, tuple[int | float, ...]] = {
    "minPent": (0, 3, 5, 7, 10),
    "majPent": (0, 2, 4, 7, 9),
    "ritusen": (0, 2, 5, 7, 9),
    "egyptian": (0, 2, 5, 7, 10),
    "kumai": (0, 2, 3, 7, 9),
    "hirajoshi": (0, 2, 3, 7, 8),
    "iwato": (0, 1, 5, 6, 10),
    "chinese": (0, 4, 6, 7, 11),
    "indian": (0, 4, 5, 7, 10),
    "pelog": (0, 1, 3, 7, 8),
    "prometheus": (0, 2, 4, 6, 11),
    "scriabin": (0, 1, 4, 7, 9),
    "gong": (0, 2, 4, 7, 9),
    "shang": (0, 2, 5, 7, 10),
    "jiao": (0, 3, 5, 8, 10),
    "zhi": (0, 2, 5, 7, 9),
    "yu": (0, 3, 5, 7, 10),
    "whole": (0, 2, 4, 6, 8, 10),
    "wholetone": (0, 2, 4, 6, 8, 10),
    "augmented": (0, 3, 4, 7, 8, 11),
    "augmented2": (0, 1, 4, 5, 8, 9),
    "hexMajor7": (0, 2, 4, 7, 9, 11),
    "hexDorian": (0, 2, 3, 5, 7, 10),
    "hexPhrygian": (0, 1, 3, 5, 8, 10),
    "hexSus": (0, 2, 5, 7, 9, 10),
    "hexMajor6": (0, 2, 4, 5, 7, 9),
    "hexAeolian": (0, 3, 5, 7, 8, 10),
    "major": (0, 2, 4, 5, 7, 9, 11),
    "ionian": (0, 2, 4, 5, 7, 9, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "aeolian": (0, 2, 3, 5, 7, 8, 10),
    "minor": (0, 2, 3, 5, 7, 8, 10),
    "locrian": (0, 1, 3, 5, 6, 8, 10),
    "harmonicMinor": (0, 2, 3, 5, 7, 8, 11),
    "harmonicMajor": (0, 2, 4, 5, 7, 8, 11),
    "melodicMinor": (0, 2, 3, 5, 7, 9, 11),
    "melodicMinorDesc": (0, 2, 3, 5, 7, 8, 10),
    "melodicMajor": (0, 2, 4, 5, 7, 8, 10),
    "bartok": (0, 2, 4, 5, 7, 8, 10),
    "hindu": (0, 2, 4, 5, 7, 8, 10),
    "todi": (0, 1, 3, 6, 7, 8, 11),
    "purvi": (0, 1, 4, 6, 7, 8, 11),
    "marva": (0, 1, 4, 6, 7, 9, 11),
    "bhairav": (0, 1, 4, 5, 7, 8, 11),
    "ahirbhairav": (0, 1, 4, 5, 7, 9, 10),
    "superLocrian": (0, 1, 3, 4, 6, 8, 10),
    "romanianMinor": (0, 2, 3, 6, 7, 9, 10),
    "hungarianMinor": (0, 2, 3, 6, 7, 8, 11),
    "neapolitanMinor": (0, 1, 3, 5, 7, 8, 11),
    "enigmatic": (0, 1, 4, 6, 8, 10, 11),
    "spanish": (0, 1, 4, 5, 7, 8, 10),
    "leadingWhole": (0, 2, 4, 6, 8, 10, 11),
    "lydianMinor": (0, 2, 4, 6, 7, 8, 10),
    "neapolitanMajor": (0, 1, 3, 5, 7, 9, 11),
    "locrianMajor": (0, 2, 4, 5, 6, 8, 10),
    "diminished": (0, 1, 3, 4, 6, 7, 9, 10),
    "octatonic": (0, 1, 3, 4, 6, 7, 9, 10),
    "diminished2": (0, 2, 3, 5, 6, 8, 9, 11),
    "octatonic2": (0, 2, 3, 5, 6, 8, 9, 11),
    "messiaen1": (0, 2, 4, 6, 8, 10),
    "messiaen2": (0, 1, 3, 4, 6, 7, 9, 10),
    "messiaen3": (0, 2, 3, 4, 6, 7, 8, 10, 11),
    "messiaen4": (0, 1, 2, 5, 6, 7, 8, 11),
    "messiaen5": (0, 1, 5, 6, 7, 11),
    "messiaen6": (0, 2, 4, 5, 6, 8, 10, 11),
    "messiaen7": (0, 1, 2, 3, 5, 6, 7, 8, 9, 11),
    "chromatic": (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11),
    "bayati": (0, 1.5, 3, 5, 7, 8, 10),
    "hijaz": (0, 1, 4, 5, 7, 8.5, 10),
    "sikah": (0, 1.5, 3.5, 5.5, 7, 8.5, 10.5),
    "rast": (0, 2, 3.5, 5, 7, 9, 10.5),
    "saba": (0, 1.5, 3, 4, 6, 8, 10),
    "iraq": (0, 1.5, 3.5, 5, 6.5, 8.5, 10.5),
}


def scale(name: Any, steps: Any) -> Pattern:
    """Turns steps of a scale into notes, as in note(scale("major", "0 .. 7")).

    Step 0 is the root. Steps past the end carry on into the next octave, and negative
    steps go down. Both arguments can be patterns: scale("<major minor>", "0 2 4").
    """
    return get_scale({})(name, steps)


def get_scale(more: Mapping[str, Sequence[int | float]]) -> Callable[[Any, Any], Pattern]:
    """Makes a scale function that knows more scales, as in my_scale = get_scale({"techno": [0, 2, 3, 5, 7, 8, 10]})."""
    table = {**SCALES, **more}

    def scale(name: Any, steps: Any) -> Pattern:
        return numbers(steps).combine(words(name), lambda step, name: _note(step, look_up(table, name, "scale")))

    return scale


def to_scale(notes: Sequence[int | float], steps: Any, octave: int | float = 12) -> Pattern:
    """Like scale, but with a list of notes instead of a name, as in to_scale([0, 2, 7], "0 1 2 3").

    octave is the distance after which the notes repeat.
    """
    return numbers(steps).fmap(lambda step: _note(step, notes, octave)) if notes else silence


def scale_with(name: Any, change: Callable[[list], Sequence[int | float]], steps: Any) -> Pattern:
    """Like scale, but changes the notes of the scale first, as in scale_with("major", raise_degree(3), "0 .. 7").

    change is given the list of notes and returns another.
    """

    def changed(name):
        notes, out = list(change(list(look_up(SCALES, name, "scale")))), []
        while notes:  # a note that is there twice is left out, in the same way as in Tidal
            out.append(notes.pop(0))
            if notes and notes[0] == out[-1]:
                notes.pop(0)
        return out

    return numbers(steps).combine(words(name), lambda step, name: _note(step, changed(name)))


def raise_degree(n: int) -> Callable[[list], list]:
    """For scale_with: raises one note of a scale by a semitone. 0 is the root."""
    return _move_degree(n, 1)


def lower_degree(n: int) -> Callable[[list], list]:
    """For scale_with: lowers one note of a scale by a semitone. 0 is the root."""
    return _move_degree(n, -1)


def _move_degree(n: int, by: int) -> Callable[[list], list]:
    def change(notes):
        at = n if 0 <= n < len(notes) else len(notes) - 1  # as in Tidal, the last note if there is no such one
        return [note + by if i == at else note for i, note in enumerate(notes)]

    return change


def _note(step: Any, notes: Sequence[int | float], octave: int | float = 12) -> int | float:
    if not isinstance(step, (int, float, Fraction)) or step != int(step):
        raise ValueError(f"a scale step must be a whole number: {step!r}")
    times, index = divmod(int(step), len(notes))
    return notes[index] + octave * times


__all__ = ["get_scale", "lower_degree", "raise_degree", "scale", "scale_with", "to_scale"]
