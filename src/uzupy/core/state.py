"""Values that are remembered from one event to the next, such as counters.

They are worked out when an event is about to be played, so they follow the order of the sound:
n(count("a")) keeps counting up however the pattern is transformed. Tidal calls them state values.
"""

from __future__ import annotations

import operator
from collections.abc import Callable, Iterable, Iterator
from typing import Any

from .pattern import Hap, Pattern, _with_arg, pure, reify

# What is remembered under each name: a number, the rest of a list, or a pattern given to set_state.
states: dict[str, Any] = {}
# The names that a pattern has looked for before there was a value.
missing: set[str] = set()


class Stateful:
    """A value that is only known once its event is played."""

    __slots__ = ("advance", "_name")

    def __init__(self, advance: Callable[[], Any], name: str):
        self.advance, self._name = advance, name

    def then(self, f: Callable[[Any], Any]) -> Stateful:
        return Stateful(lambda: f(self.advance()), self._name)

    def __repr__(self) -> str:
        return f"<{self._name}>"


def _add_operators() -> None:
    """Lets n(count("a")) + n(10) work."""

    def make(op):
        def left(self, other):
            return self.then(lambda v: op(v, other.advance() if isinstance(other, Stateful) else other))

        def right(self, other):
            return self.then(lambda v: op(other, v))

        return left, right

    for name in ("add", "sub", "mul", "truediv", "mod"):
        left, right = make(getattr(operator, name))
        setattr(Stateful, f"__{name}__", left)
        setattr(Stateful, f"__r{name}__", right)


_add_operators()


def each(value: Any, f: Callable[[Any], Any]) -> Any:
    """Applies f to a value now, or once it is known."""
    return value.then(f) if isinstance(value, Stateful) else f(value)


def take(name: str, values: Iterable[Any]) -> Pattern:
    """Takes the next value from a list for every event, and starts again at the end.

    n(take("a", [0, 2, 3])) is Tidal's nTake "a" [0, 2, 3]. A changed list is used once the old one is finished.
    """
    if isinstance(values, str):
        raise TypeError(f'give a list of values, as in take("{name}", [0, 2, 3])')

    def advance():
        rest = states.get(name)
        if isinstance(rest, Iterator):
            for value in rest:
                return value
        states[name] = rest = iter(values)
        for value in rest:
            return value
        raise ValueError(f'take("{name}", ...) needs at least one value')

    return pure(Stateful(advance, f"take {name}"))


def count(name: str) -> Pattern:
    """Counts the events: 0, 1, 2 and so on. n(count("a")) is Tidal's nCount "a"."""
    return pure(_counter(name, lambda x: x))


def count_to(name: str, limit: Any) -> Pattern:
    """Counts the events from 0 up to limit - 1, then starts again. Tidal's nCountTo."""
    return _with_arg(limit, lambda k: pure(_counter(name, lambda x: x % k)))


def _counter(name: str, wrap: Callable[[Any], Any]) -> Stateful:
    def advance():
        last = states.get(name)
        states[name] = value = wrap(last + 1) if isinstance(last, (int, float)) else 0
        return value

    return Stateful(advance, f"count {name}")


def set_state(name: str, value: Any) -> None:
    """Remembers a number or a pattern under a name, to be read with "^name". Tidal's setF.

    A count or take of the same name starts again from the beginning.
    """
    states[name] = reify(value)


def recall(name: str, convert: Callable[[str], Any]) -> Pattern:
    """The value remembered under a name, "^name" in the mini-notation. Silent if there is none."""

    def q(b, e):
        value = states.get(name)
        if value is None:
            missing.add(name)
        if value is None or isinstance(value, Iterator):
            return []
        return [
            Hap(h.whole, h.part, convert(h.value) if isinstance(h.value, str) else h.value)
            for h in reify(value).query(b, e)
        ]

    return Pattern(q)


def ctrl_in(name: Any, default: Any = 0) -> Pattern:
    """The last value that came in from outside, such as that of a knob: lpf(ctrl_in(23, 0.5).range(200, 4000)).

    Until one comes in, it is the default. "^23" in the mini-notation is the same but silent until then.
    Tidal's cF, cN, cS and so on.
    """
    stored, default = recall(str(name), lambda word: word), reify(default)
    return Pattern(lambda b, e: stored.query(b, e) or default.query(b, e))


__all__ = ["count", "count_to", "ctrl_in", "set_state", "take"]
