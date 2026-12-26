"""Chords such as c'maj'i in the mini-notation, and the arp modes. The same as in Tidal 1.10."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from .core.pattern import Hap, Pattern
from .lookup import look_up

# Semitones from the root. Names on the same line mean the same chord.
_TABLE: dict[str, tuple[int, ...]] = {
    "major maj M": (0, 4, 7),
    "aug plus sharp5": (0, 4, 8),
    "six 6": (0, 4, 7, 9),
    "sixNine six9 sixby9 6by9": (0, 4, 7, 9, 14),
    "major7 maj7 M7": (0, 4, 7, 11),
    "major9 maj9 M9": (0, 4, 7, 11, 14),
    "add9": (0, 4, 7, 14),
    "major11 maj11 M11": (0, 4, 7, 11, 14, 17),
    "add11": (0, 4, 7, 17),
    "major13 maj13 M13": (0, 4, 7, 11, 14, 21),
    "add13": (0, 4, 7, 21),
    "dom7": (0, 4, 7, 10),
    "dom9": (0, 4, 7, 14),
    "dom11": (0, 4, 7, 17),
    "dom13": (0, 4, 7, 21),
    "sevenFlat5 7f5": (0, 4, 6, 10),
    "sevenSharp5 7s5": (0, 4, 8, 10),
    "sevenFlat9 7f9": (0, 4, 7, 10, 13),
    "nine": (0, 4, 7, 10, 14),
    "eleven 11": (0, 4, 7, 10, 14, 17),
    "thirteen 13": (0, 4, 7, 10, 14, 17, 21),
    "minor min m": (0, 3, 7),
    "diminished dim": (0, 3, 6),
    "minorSharp5 msharp5 mS5": (0, 3, 8),
    "minor6 min6 m6": (0, 3, 7, 9),
    "minorSixNine minor69 min69 minSixNine m69 mSixNine m6by9": (0, 3, 9, 7, 14),
    "minor7flat5 minor7f5 min7flat5 min7f5 m7flat5 m7f5": (0, 3, 6, 10),
    "minor7 min7 m7": (0, 3, 7, 10),
    "minor7sharp5 minor7s5 min7sharp5 min7s5 m7sharp5 m7s5": (0, 3, 8, 10),
    "minor7flat9 minor7f9 min7flat9 min7f9 m7flat9 m7f9": (0, 3, 7, 10, 13),
    "minor7sharp9 minor7s9 min7sharp9 min7s9 m7sharp9 m7s9": (0, 3, 7, 10, 15),
    "diminished7 dim7": (0, 3, 6, 9),
    "minor9 min9 m9": (0, 3, 7, 10, 14),
    "minor11 min11 m11": (0, 3, 7, 10, 14, 17),
    "minor13 min13 m13": (0, 3, 7, 10, 14, 17, 21),
    "minorMajor7 minMaj7 mmaj7": (0, 3, 7, 11),
    "one 1": (0,),
    "five 5": (0, 7),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "sevenSus2 7sus2": (0, 2, 7, 10),
    "sevenSus4 7sus4": (0, 5, 7, 10),
    "nineSus4 ninesus4 9sus4": (0, 5, 7, 10, 14),
    "sevenFlat10 7f10": (0, 4, 7, 10, 15),
    "nineSharp5 9sharp5 9s5": (0, 1, 13),
    "minor9sharp5 minor9s5 min9sharp5 min9s5 m9sharp5 m9s5": (0, 1, 14),
    "sevenSharp5flat9 7s5f9": (0, 4, 8, 10, 13),
    "minor7sharp5flat9 m7sharp5flat9": (0, 3, 8, 10, 13),
    "elevenSharp 11s": (0, 4, 7, 10, 14, 18),
    "minor11sharp m11sharp m11s": (0, 3, 7, 10, 14, 18),
}
CHORDS = {name: notes for names, notes in _TABLE.items() for name in names.split()}


def as_chord(word: str) -> tuple[int, ...]:
    return look_up(CHORDS, word, "chord")


def as_modifier(word: str) -> Callable[[list], list]:
    """i inverts the chord, o opens it, d1 drops a note by an octave, 5 sets the number of notes."""
    if re.fullmatch(r"i+|i\d+", word):
        return _repeat(_invert, int(word[1:]) if word[1:].isdecimal() else len(word))
    if re.fullmatch(r"o+", word):
        return _repeat(_open, len(word))
    if re.fullmatch(r"d[1-9]\d*", word):
        return lambda notes: _drop(notes, int(word[1:]))
    if re.fullmatch(r"\d+", word):
        return lambda notes: [notes[i % len(notes)] + 12 * (i // len(notes)) for i in range(int(word)) if notes]
    raise ValueError(f"expected a chord modifier such as i, o, d1 or 5: {word}")


def _repeat(f: Callable[[list], list], times: int) -> Callable[[list], list]:
    def repeated(notes):
        for _ in range(times):
            notes = f(notes)
        return notes

    return repeated


def _invert(notes: list) -> list:
    return [*notes[1:], notes[0] + 12] if notes else notes


def _open(notes: list) -> list:
    return [notes[0] - 12, notes[2] - 12, notes[1], *notes[3:]] if len(notes) > 2 else notes


def _drop(notes: list, n: int) -> list:
    """Moves the nth note from the top down an octave."""
    if len(notes) < n:
        return notes
    i = len(notes) - n
    return [notes[i] - 12, *notes[:i], *notes[i + 1 :]]


def chord(root: Pattern, name: Pattern, *modifiers: Pattern) -> Pattern:
    """c'maj'i, where each part can be a pattern. Gives one event per note."""
    chords = root.combine(name, lambda r, notes: [r + x for x in notes], "both")
    for m in modifiers:
        chords = chords.combine(m, lambda notes, change: change(notes), "both")
    return Pattern(lambda b, e: [Hap(h.whole, h.part, x) for h in chords.query(b, e) for x in h.value])


def _converge(x: list) -> list:
    """From the outside in: first, last, second, second to last and so on."""
    return [x[i // 2] if i % 2 == 0 else x[-1 - i // 2] for i in range(len(x))]


def _pinky_up(x: list) -> list:
    return [y for a in x[:-1] for y in (a, x[-1])]


def _thumb_up(x: list) -> list:
    return [y for a in x[1:] for y in (x[0], a)]


def _there_and_back(x: list) -> list:
    """Plays the notes at both ends only once."""
    return x[:-1] + x[:0:-1]


# Each takes the notes in the order they are written.
ARPS: dict[str, Callable[[list], list]] = {
    "up": lambda x: x,
    "down": lambda x: x[::-1],
    "updown": _there_and_back,
    "downup": lambda x: _there_and_back(x[::-1]),
    "up&down": lambda x: x + x[::-1],
    "down&up": lambda x: x[::-1] + x,
    "converge": _converge,
    "diverge": lambda x: _converge(x)[::-1],
    "disconverge": lambda x: _converge(x) + _converge(x)[-2::-1],
    "pinkyup": _pinky_up,
    "pinkyupdown": lambda x: _there_and_back(_pinky_up(x)),
    "thumbup": _thumb_up,
    "thumbupdown": lambda x: _there_and_back(_thumb_up(x)),
}
