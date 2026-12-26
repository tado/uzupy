"""Shows patterns as text."""

from __future__ import annotations

from math import floor, lcm
from typing import Any

from .core.pattern import reify, sect

_WIDTH = 78


def draw_line(pattern: Any) -> None:
    """Prints a pattern as text, one letter for each event, for as many cycles as fit in a line.

    draw_line("a b*2 d") prints |a-bbd-|a-bbd-|... Tidal's drawLine.
    """
    pattern, cycles, room = reify(pattern), [], _WIDTH
    while not cycles or room > 0:
        cycle = _cycle(pattern, len(cycles))
        room -= len(cycle[0])
        if cycles and room < 0:
            break
        cycles.append(cycle)
        if len(cycle[0]) > _WIDTH:
            break
    print(f"[{len(cycles)} cycles]")
    for i in range(max(map(len, cycles))):
        print("".join(c[i] if i < len(c) else " " * len(c[0]) for c in cycles).rstrip())


def _cycle(pattern: Any, number: int) -> list[str]:
    """One line for each group of events that do not overlap."""
    haps = pattern(number, number + 1)
    steps = lcm(*(t.denominator for h in haps for t in h.part))
    rows: list[tuple[list, list[str]]] = []
    for h in haps:
        row = next((r for r in rows if all(sect(h.part, part) is None for part in r[0])), None)
        if row is None:
            rows.append(row := ([], ["."] * steps))
        row[0].append(h.part)
        begin, end = (floor((t - number) * steps) for t in h.part)
        row[1][begin:end] = (_letter(h.value) if h.has_onset() else "-") + "-" * (end - begin - 1)
    return ["|" + "".join(letters) for _, letters in rows] or ["|."]


def _letter(value: Any) -> str:
    if isinstance(value, dict):
        value = value.get("s", next(iter(value.values()), "?"))
    return str(value)[0]


__all__ = ["draw_line"]
