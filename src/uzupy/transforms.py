"""Lets transforms be written without a pattern, so they can be passed around.

    s("bd sn").jux(rev)                  Tidal: jux rev $ s "bd sn"
    s("bd sn").every(3, fast(2).rev())   Tidal: every 3 (rev . fast 2) $ s "bd sn"
    jux(rev)(s("bd sn"))                 prefix style
"""

from __future__ import annotations

from collections.abc import Callable
from inspect import signature
from typing import Any

from .core.pattern import Pattern, reify


class Transform:
    """A transform waiting for its pattern. Methods can be chained on it just like on a pattern."""

    __slots__ = ("_apply", "_name")

    def __init__(self, apply: Callable[[Pattern], Pattern], name: str):
        self._apply, self._name = apply, name

    def __call__(self, *pat: Any) -> Any:
        """Applies it to a pattern. Without one it stays as it is, so rev() is the same as rev."""
        return self._apply(reify(*pat)) if pat else self

    def __getattr__(self, method: str) -> Callable[..., Transform]:
        if method.startswith("_") or not hasattr(Pattern, method):
            raise AttributeError(f"there is no transform called {method}")

        def chained(*args: Any, **kwargs: Any) -> Transform:
            return Transform(
                lambda p: getattr(self._apply(p), method)(*args, **kwargs),
                f"{self._name}.{method}(...)",
            )

        return chained

    def __repr__(self) -> str:
        return f"<transform {self._name}>"


def _pending(method: str) -> Callable[..., Transform]:
    target = getattr(Pattern, method)

    def make(*args: Any, **kwargs: Any) -> Transform:
        return Transform(lambda p: target(p, *args, **kwargs), f"{method}(...)")

    make.__name__ = make.__qualname__ = method
    make.__doc__ = target.__doc__
    return make


def transform(f: Callable[..., Pattern]) -> Any:
    """Makes a function a method of all patterns, and returns the form that waits for its pattern."""
    name = f.__name__
    assert not hasattr(Pattern, name), f"{name} is already a method"
    setattr(Pattern, name, f)
    return _pending(name) if len(signature(f).parameters) > 1 else Transform(f, name)


rev = Transform(Pattern.rev, "rev")
fast = _pending("fast")
slow = _pending("slow")
early = _pending("early")
late = _pending("late")
every = _pending("every")
iter = _pending("iter")
off = _pending("off")
superimpose = _pending("superimpose")
jux = _pending("jux")
arp = _pending("arp")
chop = _pending("chop")
gap = _pending("gap")
struct = _pending("struct")
euclid = _pending("euclid")
distrib = _pending("distrib")
degrade_by = _pending("degrade_by")
sometimes_by = _pending("sometimes_by")
sometimes = _pending("sometimes")
often = _pending("often")
rarely = _pending("rarely")
add = _pending("add")
sub = _pending("sub")
mul = _pending("mul")
div = _pending("div")
mod = _pending("mod")
keep = _pending("keep")
fade_in = _pending("fade_in")
fade_in_from = _pending("fade_in_from")
fade_out = _pending("fade_out")
fade_out_from = _pending("fade_out_from")
segment = _pending("segment")
filter_when = _pending("filter_when")

__all__ = [
    "add", "arp", "chop", "degrade_by", "distrib", "div", "early", "euclid", "every", "fade_in",
    "fade_in_from", "fade_out", "fade_out_from", "fast", "filter_when", "gap", "iter", "jux", "keep", "late",
    "mod", "mul", "off", "often", "rarely", "rev", "segment", "slow", "sometimes", "sometimes_by", "struct",
    "sub", "superimpose",
]
