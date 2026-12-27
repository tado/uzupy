"""Time, events and patterns.

A pattern is a function that takes a time span (begin, end) and returns a list of events.
Time is a Fraction counted in cycles, so errors never build up however long it plays.
The behaviour follows Tidal 1.10 (checked in tests/golden).
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from fractions import Fraction
from math import floor
from typing import Any

Span = tuple[Fraction, Fraction]


def to_time(x: Any) -> Fraction:
    """Converts a number to a time. Floats such as 1/3 and 0.1 become the fraction you meant."""
    if isinstance(x, float):
        return Fraction(x).limit_denominator(1_000_000)
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    raise TypeError(f"a time must be a number: {x!r}")


def sect(a: Span, b: Span) -> Span | None:
    """The overlap of two time spans, or None if they only touch at the edges."""
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    if lo > hi:
        return None
    if lo == hi and ((lo == a[1] and a[0] < a[1]) or (lo == b[1] and b[0] < b[1])):
        return None
    return (lo, hi)


class Hap:
    """A single event.

    whole is its full length, part is the piece that falls inside the query.
    For continuous signals such as sine, whole is None.
    """

    __slots__ = ("whole", "part", "value")

    def __init__(self, whole: Span | None, part: Span, value: Any):
        self.whole, self.part, self.value = whole, part, value

    @property
    def span(self) -> Span:
        return self.whole or self.part

    def has_onset(self) -> bool:
        """Whether this includes the start of the event. Only then does it make a sound."""
        return self.whole is not None and self.whole[0] == self.part[0]

    def __repr__(self) -> str:
        w = "~" if self.whole is None else f"{self.whole[0]}>{self.whole[1]}"
        frag = "" if self.whole in (None, self.part) else f" [{self.part[0]}>{self.part[1]}]"
        v = self.value
        if isinstance(v, dict):
            v = ", ".join(f"{k}: {x!r}" for k, x in v.items())
        return f"({w}){frag} | {v}"


Query = Callable[[Fraction, Fraction], list[Hap]]

_results: ContextVar[dict[Hashable, Any] | None] = ContextVar("results", default=None)


@contextmanager
def remembering() -> Iterator[None]:
    """Until the end of the block, remembered() works out each thing only once."""
    token = _results.set({})
    try:
        yield
    finally:
        _results.reset(token)


def remembered(key: Hashable, make: Callable[[], Any]) -> Any:
    """For results that take long and are needed many times within one query, such as a whole cycle.

    They are not kept for the next query, because values such as "^name" may have changed by then.
    """
    results = _results.get()
    if results is None:
        return make()
    if key not in results:
        results[key] = make()
    return results[key]


class Pattern:
    __slots__ = ("query",)

    def __init__(self, query: Query):
        self.query = query

    def __call__(self, begin: Any, end: Any) -> list[Hap]:
        """Returns the events from begin to end (for inspection)."""
        return self.query(to_time(begin), to_time(end))

    def __repr__(self) -> str:
        haps = sorted(self(0, 1), key=lambda h: h.part)
        return "\n".join(map(repr, haps)) or "(no events in the first cycle)"

    # ── Basic operations on values and time ───────────

    def fmap(self, f: Callable[[Any], Any]) -> Pattern:
        """Applies f to every value."""
        return Pattern(lambda b, e: [Hap(h.whole, h.part, f(h.value)) for h in self.query(b, e)])

    def filter_values(self, test: Callable[[Any], bool]) -> Pattern:
        return Pattern(lambda b, e: [h for h in self.query(b, e) if test(h.value)])

    def _split(self) -> Pattern:
        """Splits queries at cycle boundaries."""

        def q(b, e):
            if floor(b) == floor(e) or e == floor(b) + 1:
                return self.query(b, e)
            out = []
            while b < e:
                n = min(Fraction(floor(b) + 1), e)
                out += self.query(b, n)
                b = n
            return out

        return Pattern(q)

    def _time(self, to_inner: Callable, to_outer: Callable) -> Pattern:
        def q(b, e):
            return [
                Hap(
                    h.whole and (to_outer(h.whole[0]), to_outer(h.whole[1])),
                    (to_outer(h.part[0]), to_outer(h.part[1])),
                    h.value,
                )
                for h in self.query(to_inner(b), to_inner(e))
            ]

        return Pattern(q)

    def _fast(self, n: Any) -> Pattern:
        n = to_time(n)
        if n == 0:
            return silence
        if n < 0:
            return self._fast(-n).rev()
        if n == 1:
            return self
        return self._time(lambda t: t * n, lambda t: t / n)

    def _early(self, t: Any) -> Pattern:
        t = to_time(t)
        return self._time(lambda x: x + t, lambda x: x - t)

    def _focus(self, start: Fraction, stop: Fraction) -> Pattern:
        """Squeezes one cycle into the given time. The cycles before and after it are still there."""
        if start == stop:
            return silence
        size, c = stop - start, floor(start)
        return self._time(lambda t: (t - start) / size + c, lambda t: (t - c) * size + start)

    def _zoom(self, start: Any, stop: Any) -> Pattern:
        """Stretches one part of every cycle to fill the cycle."""
        start, stop = to_time(start), to_time(stop)
        size = stop - start
        if size <= 0:
            return silence

        def q(b, e):
            c = floor(b)
            return self._time(lambda t: (t - c) * size + start + c, lambda t: (t - start - c) / size + c).query(b, e)

        return Pattern(q)._split()

    def _compress(self, start: Any, stop: Any) -> Pattern:
        """Squeezes every cycle into one part of it, with silence around it."""
        start, stop = to_time(start), to_time(stop)
        if not 0 <= start < stop <= 1:
            return silence
        return timecat((start, silence), (stop - start, self), (1 - stop, silence))

    def _compress_to(self, start: Fraction, stop: Fraction) -> Pattern:
        return self._compress(start - floor(start), stop - floor(start))

    def _when(self, test: Callable[[Fraction], bool], changed: Pattern) -> Pattern:
        """Another pattern in the cycles that pass the test. The test is given the start of the query."""
        return Pattern(lambda b, e: (changed if test(b) else self).query(b, e))._split()

    def filter_when(self, test: Callable[[Fraction], bool]) -> Pattern:
        """Keeps only the events whose start passes the test, as in filter_when(lambda t: t >= 4)."""
        return Pattern(lambda b, e: [h for h in self.query(b, e) if test(h.span[0])])

    # ── Flattening patterns of patterns ───────────────

    def inner_bind(self, f: Callable[[Any], Pattern]) -> Pattern:
        """Takes the lengths from the inner pattern. Used for patterned arguments."""

        def q(b, e):
            out = []
            for o in self.query(b, e):
                for i in f(o.value).query(*o.part):
                    if (p := sect(o.part, i.part)) is not None:
                        out.append(Hap(i.whole, p, i.value))
            return out

        return Pattern(q)

    def both_bind(self, f: Callable[[Any], Pattern]) -> Pattern:
        """Takes the lengths from the overlap of the outer and inner patterns."""
        return self._bind_haps(lambda h: f(h.value))

    def squeeze_bind(self, f: Callable[[Any], Pattern]) -> Pattern:
        """Squeezes one cycle of the inner pattern into each event."""
        return self._bind_haps(lambda h: f(h.value)._focus(*h.span))

    def _bind_haps(self, f: Callable[[Hap], Pattern]) -> Pattern:
        def q(b, e):
            out = []
            for o in self.query(b, e):
                for i in f(o).query(*o.part):
                    w = None
                    if o.whole and i.whole and (w := sect(o.whole, i.whole)) is None:
                        continue
                    if (p := sect(o.part, i.part)) is not None:
                        out.append(Hap(w, p, i.value))
            return out

        return Pattern(q)

    # ── Combining two patterns ────────────────────────

    def combine(self, other: Any, f: Callable[[Any, Any], Any], how: str = "left") -> Pattern:
        """how says where the rhythm comes from: left (|+), right (+|) or both (|+|)."""
        other = reify(other)
        if how == "left":

            def q(b, e):
                out = []
                for a in self.query(b, e):
                    for c in other.query(*a.span):
                        if (p := sect(a.part, c.part)) is not None:
                            out.append(Hap(a.whole, p, f(a.value, c.value)))
                return out

            return Pattern(q)
        if how == "right":
            return other.combine(self, lambda c, a: f(a, c), "left")
        if how == "both":

            def q(b, e):
                out, others = [], other.query(b, e)
                for a in self.query(b, e):
                    for c in others:
                        p = sect(a.part, c.part)
                        if p is None:
                            continue
                        w = sect(a.whole, c.whole) if a.whole and c.whole else None
                        out.append(Hap(w, p, f(a.value, c.value)))
                return out

            return Pattern(q)
        raise ValueError(f"how must be left, right or both: {how!r}")

    def set(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's #. Values with the same name are replaced by the right-hand side."""
        return self.combine(other, _replace, how)

    def add(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |+ (|+| with how="both")."""
        return self.combine(other, _union(lambda a, b: a + b), how)

    def sub(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |-."""
        return self.combine(other, _union(lambda a, b: a - b), how)

    def mul(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |*."""
        return self.combine(other, _union(lambda a, b: a * b), how)

    def div(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |/."""
        return self.combine(other, _union(lambda a, b: a / b), how)

    def mod(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |%, the remainder of a division."""
        return self.combine(other, _union(lambda a, b: a % b), how)

    def keep(self, other: Any, how: str = "left") -> Pattern:
        """Tidal's |<. The opposite of set: values that are already there stay as they are."""
        return self.combine(other, _union(lambda a, b: a), how)

    __add__, __sub__, __mul__, __truediv__, __mod__ = add, sub, mul, div, mod

    def __radd__(self, other: Any) -> Pattern:
        return reify(other).add(self)

    def __rmul__(self, other: Any) -> Pattern:
        return reify(other).mul(self)

    # ── Transforms ────────────────────────────────────

    def fast(self, n: Any) -> Pattern:
        """Speeds the pattern up n times."""
        return _with_arg(n, self._fast)

    def slow(self, n: Any) -> Pattern:
        """Slows the pattern down n times."""
        return _with_arg(n, lambda x: self._fast(1 / to_time(x)) if x else silence)

    def early(self, t: Any) -> Pattern:
        """Shifts the pattern t cycles earlier. Tidal's <~."""
        return _with_arg(t, self._early)

    def late(self, t: Any) -> Pattern:
        """Shifts the pattern t cycles later. Tidal's ~>."""
        return _with_arg(t, lambda x: self._early(-to_time(x)))

    def rev(self) -> Pattern:
        """Reverses each cycle."""

        def q(b, e):
            c = 2 * floor(b) + 1
            return [
                Hap(
                    h.whole and (c - h.whole[1], c - h.whole[0]),
                    (c - h.part[1], c - h.part[0]),
                    h.value,
                )
                for h in self.query(c - e, c - b)
            ]

        return Pattern(q)._split()

    def every(self, n: Any, f: Any, offset: Any = 0) -> Pattern:
        """Applies f once every n cycles.

        every(3, rev) changes cycles 0, 3 and 6. every(3, rev, offset=1) changes 1, 4 and 7, like Tidal's every' 3 1.
        """
        changed = as_transform(f)(self)

        def each(k, at):
            return self._when(lambda t: floor(t) % k == at, changed) if k > 0 else self

        return _with_arg(n, lambda k: _with_arg(offset, lambda at: each(k, at)))

    def iter(self, n: Any) -> Pattern:
        """Starts 1/n of a cycle further into the pattern each cycle, and is back at the start after n cycles.

        As in Tidal, a pattern that changes from cycle to cycle moves on only once every n cycles.
        """
        return _with_arg(n, lambda k: cat(*(self._early(Fraction(i, int(k))) for i in range(int(k)))))

    def off(self, t: Any, f: Any) -> Pattern:
        """Layers a copy shifted t cycles later with f applied."""
        return stack(self, as_transform(f)(self.late(t)))

    def superimpose(self, f: Any) -> Pattern:
        """Layers a copy with f applied."""
        return stack(self, as_transform(f)(self))

    def jux(self, f: Any) -> Pattern:
        """Plays the original on the left and a copy with f applied on the right.

        If pan is already set, only the right side is moved, by 1.
        """

        def panned(offset):
            return self.fmap(lambda v: {**v, "pan": v["pan"] + offset if "pan" in v else offset})

        return stack(panned(0.0), as_transform(f)(panned(1.0)))

    def arp(self, mode: Any = "up") -> Pattern:
        """Plays the notes of a chord one after another within the time of the chord.

        The modes are up, down, updown, downup, up&down, down&up, converge, diverge,
        disconverge, pinkyup, pinkyupdown, thumbup and thumbupdown.
        """
        from ..chords import ARPS
        from ..lookup import look_up

        return reify(mode).inner_bind(lambda name: self._spread(look_up(ARPS, name, "arp mode")))

    def _spread(self, arrange: Callable[[list], list]) -> Pattern:
        """Divides the time of each chord between its notes, in the order given by arrange."""

        def one_by_one(start, stop, values):
            values = arrange(values)
            step = (stop - start) / max(len(values), 1)
            return [((start + i * step, start + (i + 1) * step), v) for i, v in enumerate(values)]

        return self._each_chord(one_by_one)

    def _each_chord(self, place: Callable[[Fraction, Fraction, list], list[tuple[Span, Any]]]) -> Pattern:
        """Gives the notes of each chord a new time. place gets the time of the chord and its values.

        A chord is whatever sounds together at a given moment with the same whole, so the
        result does not depend on how long the query is.
        """

        def q(b, e):
            chords: dict[Span, list[Hap]] = {}
            for h in self.query(b, e):
                if h.whole:
                    chords.setdefault(h.whole, []).append(h)
            out = []
            for (start, stop), haps in chords.items():
                cuts = sorted({t for h in haps for t in h.part})
                for lo, hi in zip(cuts, cuts[1:] or cuts):
                    values = [h.value for h in haps if h.part[0] <= lo and hi <= h.part[1]]
                    for whole, v in place(start, stop, values):
                        if (p := sect(whole, (lo, hi))) is not None:
                            out.append(Hap(whole, p, v))
            return out

        return Pattern(q)

    def chop(self, n: Any) -> Pattern:
        """Cuts each sample into n parts and plays them one after another within the time of the event.

        If begin and end are both set, only that range of the sample is cut.
        """
        return _with_arg(n, lambda k: self._chop(int(k)))

    def _chop(self, n: int) -> Pattern:
        def cut(value, i):
            begin, end = 0.0, 1.0
            if isinstance(value, dict) and "begin" in value and "end" in value:
                begin, end = value["begin"], value["end"]
            size = end - begin
            return _replace(value, {"begin": begin + size * i / n, "end": begin + size * (i + 1) / n})

        def q(b, e):
            out = []
            for h in self.query(b, e):
                start, stop = h.span
                for i in range(n):
                    whole = (start + (stop - start) * i / n, start + (stop - start) * (i + 1) / n)
                    if (p := sect(whole, h.part)) is not None:
                        out.append(Hap(h.whole and whole, p, cut(h.value, i)))
            return out

        return Pattern(q)

    def gap(self, n: Any) -> Pattern:
        """Like chop, but silent for every other 1/n of a cycle.

        Tidal switches to sample number 1 if n is not set. Here it stays at 0, as in chop.
        """

        def gated(k):
            gate = cat(pure({}), silence)._fast(k)
            return gate.combine(self._chop(k), _replace, "both")

        return _with_arg(n, lambda k: gated(int(k)))

    def degrade_by(self, amount: Any) -> Pattern:
        """Randomly drops events. amount is the proportion to drop."""
        return _with_arg(amount, lambda x: self._keep_random(lambda r: r >= x))

    def sometimes_by(self, amount: Any, f: Any) -> Pattern:
        """Applies f to a random selection of events. amount is the proportion."""
        chosen = _with_arg(amount, lambda x: self._keep_random(lambda r: r < x))
        return stack(self.degrade_by(amount), as_transform(f)(chosen))

    def sometimes(self, f: Any) -> Pattern:
        """Applies f to a random half of the events."""
        return self.sometimes_by(0.5, f)

    def often(self, f: Any) -> Pattern:
        """Applies f to a random 75% of the events."""
        return self.sometimes_by(0.75, f)

    def rarely(self, f: Any) -> Pattern:
        """Applies f to a random 25% of the events."""
        return self.sometimes_by(0.25, f)

    def _keep_random(self, test: Callable[[float], bool], seed: int = 0) -> Pattern:
        from .signal import rand

        source = rand._early(Fraction(seed, 10000)) if seed else rand
        return (
            self.combine(source, lambda v, r: (v, r))
            .filter_values(lambda vr: test(vr[1]))
            .fmap(lambda vr: vr[0])
        )

    def fade_out(self, cycles: Any) -> Pattern:
        """Drops more and more events during the first cycles, until none are left."""
        return self.fade_out_from(0, cycles)

    def fade_out_from(self, start: Any, cycles: Any) -> Pattern:
        """Like fade_out, but begins at the cycle start."""
        return _progress(start, cycles).inner_bind(self.degrade_by)

    def fade_in(self, cycles: Any) -> Pattern:
        """Starts from silence and lets more and more events through during the first cycles."""
        return self.fade_in_from(0, cycles)

    def fade_in_from(self, start: Any, cycles: Any) -> Pattern:
        """Like fade_in, but begins at the cycle start."""
        return _progress(start, cycles).inner_bind(lambda x: self.degrade_by(1 - x))

    # ── Rhythm ────────────────────────────────────────

    def struct(self, rhythm: Any) -> Pattern:
        """Plays the pattern in the rhythm of a pattern of t and f, as in struct("t f t*2 t(3,8)")."""
        return bools(rhythm).filter_values(bool).combine(self, lambda _, v: v)

    def euclid(self, k: Any, n: Any, rotation: Any = 0) -> Pattern:
        """Spreads k repeats of the pattern as evenly as possible over n steps, like bd(3,8,2)."""
        return euclid(self, k, n, rotation)

    def distrib(self, *steps: Any) -> Pattern:
        """A Euclidean rhythm made out of another one.

        distrib(9, 16) is the same as euclid(9, 16). distrib(5, 9, 16) plays 5 of those 9 beats, spread
        evenly, and distrib(9, 16, 5) plays the first 5 of them.
        """
        counts = pure(())
        for n in steps:
            counts = counts.combine(n, lambda ns, n: (*ns, int(n)), "both")
        return counts.both_bind(self._distrib)

    def _distrib(self, steps: tuple[int, ...]) -> Pattern:
        beats = [True] * steps[-1] if steps else []
        for k, n in zip(steps, steps[1:]):
            rest = iter(beats)
            beats = [on and next(rest, False) for on in bjorklund(k, n)]
        return self.struct(seq(*beats))

    # ── For continuous signals ────────────────────────

    def range(self, lo: Any, hi: Any) -> Pattern:
        """Scales values from 0..1 to lo..hi."""
        bounds = reify(lo).combine(hi, lambda a, b: (a, b), "both")
        return self.combine(bounds, lambda v, r: r[0] + v * (r[1] - r[0]))

    def segment(self, n: Any) -> Pattern:
        """Samples the pattern n times per cycle."""
        return pure(None).fast(n).combine(self, lambda _, v: v)


def _with_arg(arg: Any, f: Callable[[Any], Pattern]) -> Pattern:
    """Uses a number as it is, and a string or pattern as an argument that changes over time."""
    if isinstance(arg, (int, float, Fraction)):
        return f(arg)
    return numbers(arg).inner_bind(f)


def _with_args(args: Iterable[Any], f: Callable[..., Pattern]) -> Pattern:
    """The same for several arguments at once."""
    first, *rest = args
    return _with_arg(first, lambda x: _with_args(rest, lambda *xs: f(x, *xs)) if rest else f(x))


def unpack(values: tuple) -> tuple | list:
    """Lets several values be given one by one or as one list."""
    return values[0] if len(values) == 1 and isinstance(values[0], (list, tuple)) else values


def numbers(x: Any) -> Pattern:
    """Reads a string as numbers. That includes lengths such as q for 1/4."""
    from ..mini import as_number, mini

    return mini(x, as_number) if isinstance(x, str) else reify(x)


def words(x: Any) -> Pattern:
    """Reads a string as words, even if they look like numbers."""
    from ..mini import as_word, mini

    return mini(x, as_word) if isinstance(x, str) else reify(x)


def bools(x: Any) -> Pattern:
    """Reads a string as t and f."""
    from ..mini import as_bool, mini

    if isinstance(x, str):
        return mini(x, as_bool)
    return reify(x).fmap(lambda v: as_bool(v) if isinstance(v, str) else bool(v))


def _union(op: Callable[[Any, Any], Any]) -> Callable[[Any, Any], Any]:
    """Applies op name by name for controls, and directly for numbers."""

    def f(a, b):
        da, db = isinstance(a, dict), isinstance(b, dict)
        if da and db:
            return {**a, **{k: op(a[k], v) if k in a else v for k, v in b.items()}}
        if da or db:
            raise TypeError(
                f"cannot combine {a!r} and {b!r}. "
                "Name the value, as in note(...) or gain(...)"
            )
        return op(a, b)

    return f


_replace = _union(lambda a, b: b)


def _progress(start: Any, cycles: Any) -> Pattern:
    """Goes from 0 to 1 during the given number of cycles, and stays there."""
    start, cycles = to_time(start), to_time(cycles)
    if cycles <= 0:
        raise ValueError("the number of cycles must be greater than 0")
    return Pattern(lambda b, e: [Hap(None, (b, e), min(max(float((b - start) / cycles), 0.0), 1.0))])


def as_transform(f: Any) -> Callable[[Pattern], Pattern]:
    """Turns the f given to every, jux and so on into a function.

    A pattern such as room(0.9) means the same as # room 0.9, and id changes nothing, as in Tidal.
    """
    if isinstance(f, Pattern):
        return lambda p: p.set(f)
    if f is id:  # Python's own, which would give a number
        return lambda p: p
    if callable(f):
        return f
    raise TypeError(f"expected a transform such as rev or fast(2): {f!r}")


silence = Pattern(lambda b, e: [])


def pure(value: Any) -> Pattern:
    """Gives value once per cycle."""

    def q(b, e):
        c = floor(b)
        return [Hap((Fraction(c), Fraction(c + 1)), (b, e), value)]

    return Pattern(q)._split()


def reify(x: Any) -> Pattern:
    """Reads strings as mini-notation and turns any other value into one event per cycle."""
    if isinstance(x, Pattern):
        return x
    if isinstance(x, str):
        from ..mini import mini

        return mini(x)
    return pure(x)


def stack(*pats: Any) -> Pattern:
    """Plays the patterns at the same time."""
    ps = [reify(p) for p in pats]
    return Pattern(lambda b, e: [h for p in ps for h in p.query(b, e)])


def cat(*pats: Any) -> Pattern:
    """Plays the patterns one after another, one cycle each."""
    ps = [reify(p) for p in pats]
    n = len(ps)
    if n == 0:
        return silence

    def q(b, e):
        c = floor(b)
        i = c % n
        shift = c - (c - i) // n
        return ps[i]._early(-shift).query(b, e)

    return Pattern(q)._split()


def timecat(*parts: tuple[Any, Any]) -> Pattern:
    """Lays out (relative length, pattern) pairs over one cycle."""
    pairs = [(to_time(w), reify(p)) for w, p in parts if w > 0]
    if not pairs:
        return silence
    if len(pairs) == 1:
        return pairs[0][1]
    total = sum(w for w, _ in pairs)
    segments, pos = [], Fraction(0)
    for w, p in pairs:
        segments.append((pos, pos + w / total, p))
        pos += w / total

    def q(b, e):
        c, out = floor(b), []
        for s0, s1, p in segments:
            start, dur = c + s0, s1 - s0
            x = sect((b, e), (start, c + s1))
            if x is not None:
                out += p._time(
                    lambda t, start=start, dur=dur: (t - start) / dur + c,
                    lambda t, start=start, dur=dur: (t - c) * dur + start,
                ).query(*x)
        return out

    return Pattern(q)._split()


def seq(*pats: Any) -> Pattern:
    """Lays out the patterns evenly over one cycle."""
    return timecat(*((1, p) for p in pats))


def run(n: Any) -> Pattern:
    """Counts from 0 to n-1 in one cycle: run(4) is "0 1 2 3"."""
    return reify(n).both_bind(lambda k: seq(*range(int(k))))


def bjorklund(k: int, n: int) -> list[bool]:
    """Spreads k hits as evenly as possible over n steps. A negative k inverts the result."""
    if n <= 0:
        return []
    if k < 0:
        return [not x for x in bjorklund(-k, n)]
    if k == 0 or k >= n:
        return [k > 0] * max(k, n)  # as in Tidal, bd(9,8) has 9 steps
    a, b = [[True]] * k, [[False]] * (n - k)
    while len(b) > 1:
        m = min(len(a), len(b))
        rest = a[m:] or b[m:]
        a, b = [x + y for x, y in zip(a, b)], rest
    return [bit for group in a + b for bit in group]


def euclid(pat: Pattern, k: Any, n: Any, rotation: Any = 0, fill: Callable[[bool, Any], Any] | None = None) -> Pattern:
    """Euclidean rhythm, the same as bd(3,8,2) in the mini-notation.

    With fill, the steps between the beats are not silent. It gives the value of each step.
    """

    def one(k, n, r):
        if n <= 0:
            return silence
        beats = bjorklund(int(k), int(n))
        steps = seq(*beats).combine(pat, fill, "both") if fill else seq(*(pat if on else silence for on in beats))
        return steps._early(Fraction(int(r), int(n))) if r else steps

    return _with_arg(k, lambda kv: _with_arg(n, lambda nv: _with_arg(rotation, lambda rv: one(kv, nv, rv))))


__all__: Iterable[str] = [
    "Hap", "Pattern", "cat", "pure", "run", "seq", "silence", "stack", "timecat",
]
