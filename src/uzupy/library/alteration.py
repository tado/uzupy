"""Changing the events of a pattern: repeating, cutting, shuffling and so on."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from itertools import accumulate, combinations
from math import exp, floor, log
from typing import Any

from ..core.pattern import (
    Hap, Pattern, _with_arg, _with_args, as_transform, cat, numbers, pure, reify, remembered, run, sect, seq,
    silence, stack, timecat, to_time, unpack,
)
from ..core.signal import cycle_choose, irand, time_to_rand
from ..transforms import Transform, transform
from .randomness import randrun
from .timing import outside, within

# ── Values ────────────────────────────────────────────


@transform
def rangex(pat: Pattern, lo: Any, hi: Any) -> Pattern:
    """Like range, but on an exponential curve, which suits frequencies: sine.rangex(20, 2000)."""
    bounds = numbers(lo).combine(numbers(hi), lambda a, b: (log(a), log(b)), "both")
    return pat.combine(bounds, lambda v, r: exp(r[0] + v * (r[1] - r[0])))


@transform
def quantise(pat: Pattern, n: Any) -> Pattern:
    """Rounds the values to the nearest 1/n."""
    return _with_arg(n, lambda k: pat.fmap(lambda v: round(v * k) / k))


# ── Dropping and repeating events ─────────────────────


@transform
def degrade(pat: Pattern) -> Pattern:
    """Randomly drops half of the events."""
    return pat.degrade_by(0.5)


@transform
def undegrade_by(pat: Pattern, amount: Any) -> Pattern:
    """Keeps exactly the events that degrade_by drops with the same amount."""
    return _with_arg(amount, lambda x: pat._keep_random(lambda r: r < x))


@transform
def ply(pat: Pattern, n: Any) -> Pattern:
    """Repeats each event n times within its own time."""
    return _with_arg(n, lambda k: pat.squeeze_bind(lambda v: pure(v)._fast(k)))


@transform
def ply_with(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Like ply, but applies f once more to each repeat, as in ply_with(4, mul(gain(0.8)))."""
    f = as_transform(f)

    def build(k):
        out = pat
        for _ in range(int(k) - 1):
            out = stack(pat, f(out))
        return out._spread(lambda values: values)

    return _with_arg(n, build)


@transform
def space_out(pat: Pattern, *lengths: Any) -> Pattern:
    """Repeats the pattern with each cycle squeezed or stretched to these lengths, as in space_out(4, 2, 1)."""
    lengths = [to_time(x) for x in unpack(lengths)]
    return timecat(*((x, pat) for x in lengths))._fast(1 / sum(lengths)) if any(lengths) else silence


@transform
def stutter(pat: Pattern, n: Any, time: Any) -> Pattern:
    """Plays the pattern n times, each time cycles later than the one before."""
    return _with_args((n, time), lambda k, t: stack(*(pat._early(-i * to_time(t)) for i in range(int(k)))))


@transform
def stripe(pat: Pattern, n: Any) -> Pattern:
    """Repeats the pattern n times per cycle, at random speeds that still fill the cycle exactly."""

    def build(k):
        def q(b, e):
            c = floor(b)
            weights = [1 + floor(3 * time_to_rand(c + Fraction(i, k))) for i in range(k)]
            ends = [Fraction(x, sum(weights)) for x in accumulate(weights)]
            out = []
            for i, (start, stop) in enumerate(zip([Fraction(0), *ends], ends)):
                if (part := sect((b, e), (c + start, c + stop))) is not None:
                    out += pat._early(-i * k)._compress(start, stop).query(*part)
            return out

        return Pattern(q)._split()

    return _with_arg(n, lambda k: build(int(k)))


@transform
def slowstripe(pat: Pattern, n: Any) -> Pattern:
    """Like stripe, but over n cycles."""
    return pat.stripe(n).slow(n)


@transform
def palindrome(pat: Pattern) -> Pattern:
    """Plays each cycle forwards and then backwards."""
    return cat(pat, pat.rev())


@transform
def snowball(pat: Pattern, depth: int, combine: Callable[[Pattern, Pattern], Pattern], f: Any) -> Pattern:
    """Adds one more version of the pattern each cycle, always changed by f once more.

    combine says how they are put together, as in snowball(3, stack, fast(2)) or snowball(3, Pattern.add, slow(2)).
    """
    f, changed, out = as_transform(f), pat, [pat]
    for _ in range(depth - 1):
        changed = f(changed)
        out.append(combine(out[-1], changed))
    return cat(*out[:depth])


@transform
def soak(pat: Pattern, depth: int, f: Any) -> Pattern:
    """Applies f once more each cycle, and starts again after depth cycles."""
    f, out = as_transform(f), [pat]
    for _ in range(depth - 1):
        out.append(f(out[-1]))
    return cat(*out[:depth])


# ── Playing only a part ───────────────────────────────


@transform
def trunc(pat: Pattern, share: Any) -> Pattern:
    """Cuts off the end of each cycle, so that only the given share of it is left."""
    return _with_arg(share, lambda t: pat._zoom(0, t)._compress(0, t))


@transform
def linger(pat: Pattern, share: Any) -> Pattern:
    """Repeats only the first part of each cycle, for example the first quarter with linger(0.25).

    A negative share repeats the last part, and as in Tidal it is played backwards.
    """

    def build(t):
        if t == 0:
            return silence
        return pat._zoom(*((0, t) if t > 0 else (1 + to_time(t), 1)))._fast(1 / to_time(t))

    return _with_arg(share, build)


@transform
def chunk(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Divides the pattern into n parts and applies f to one of them each cycle, from first to last.

    With a negative n it goes from last to first.
    """

    def build(k):
        def part(i):
            return pat.within(Fraction(i, abs(k)), Fraction(i + 1, abs(k)), f)

        if k >= 0:
            return cat(*map(part, range(k)))
        return run(-k).rev()._fast(Fraction(1, -k)).both_bind(part)

    return _with_arg(n, lambda k: build(int(k)))


@transform
def chunk_back(pat: Pattern, n: Any, f: Any) -> Pattern:
    """Like chunk, but from the last part to the first. Tidal's chunk'."""
    return _with_arg(n, lambda k: pat.chunk(-k, f))


@transform
def loop_first(pat: Pattern) -> Pattern:
    """Plays the first cycle of the pattern again and again."""
    return Pattern(lambda b, e: pat._early(-floor(b)).query(b, e))._split()


@transform
def time_loop(pat: Pattern, n: Any) -> Pattern:
    """Plays the first n cycles of the pattern again and again."""
    return pat.outside(n, loop_first)


@transform
def bite(pat: Pattern, n: Any, order: Any) -> Pattern:
    """Cuts each cycle into n parts and plays them in the order of a pattern, as in bite(4, "0 2*2")."""

    def build(k):
        return numbers(order).squeeze_bind(lambda i: pat._zoom(Fraction(int(i) % k, k), Fraction(int(i) % k + 1, k)))

    return _with_arg(n, lambda k: build(int(k)))


@transform
def ribbon(pat: Pattern, offset: Any, cycles: Any) -> Pattern:
    """Cuts a piece out of the pattern, from offset on and as long as cycles, and loops it."""

    def build(at, length):
        loops = pure(None)._fast(1 / to_time(length))
        return loops._bind_haps(lambda h: pat._early(to_time(at) - h.whole[0]))

    return _with_args((offset, cycles), build)


@transform
def rib(pat: Pattern, offset: Any, cycles: Any) -> Pattern:
    """Short for ribbon."""
    return pat.ribbon(offset, cycles)


# ── Shuffling ─────────────────────────────────────────


@transform
def shuffle(pat: Pattern, n: Any) -> Pattern:
    """Cuts each cycle into n parts and plays them in random order, each of them once."""
    return _with_arg(n, lambda k: _rearrange(pat, int(k), randrun(k)))


@transform
def scramble(pat: Pattern, n: Any) -> Pattern:
    """Cuts each cycle into n parts and picks n times one of them at random."""
    return _with_arg(n, lambda k: _rearrange(pat, int(k), irand(k).segment(k)))


def _rearrange(pat: Pattern, n: int, order: Pattern) -> Pattern:
    parts = [cat(*[pat._zoom(Fraction(i, n), Fraction(i + 1, n))] * n)._fast(n) for i in range(n)]
    return order.inner_bind(lambda i: parts[i])


@transform
def rot(pat: Pattern, n: Any) -> Pattern:
    """Moves the values n events to the left within each cycle, and leaves the rhythm as it is."""

    def build(k):
        def q(b, e):
            c = floor(b)
            haps = remembered(("rot", pat, c), lambda: _in_order(pat, c))
            moved = (Hap(h.whole, h.part, haps[(i + k) % len(haps)].value) for i, h in enumerate(haps))
            return [Hap(h.whole, p, h.value) for h in moved if (p := sect(h.part, (b, e))) is not None]

        return Pattern(q)._split()

    return _with_arg(n, lambda k: build(int(k)))


def _in_order(pat: Pattern, cycle: int) -> list[Hap]:
    haps = pat.query(Fraction(cycle), Fraction(cycle + 1))
    return _join(sorted(haps, key=lambda h: (h.span, h.part)))


def _join(haps: list[Hap]) -> list[Hap]:
    """Joins events that come in several pieces."""
    out: list[Hap] = []
    for h in haps:
        last = out[-1] if out else None
        if last and h.whole and h.whole == last.whole and h.part[0] == last.part[1] and h.value == last.value:
            out[-1] = Hap(h.whole, (last.part[0], h.part[1]), h.value)
        else:
            out.append(h)
    return out


def permstep(n: int, values: list[Any], pat: Any) -> Pattern:
    """Divides a cycle of n steps between some values, as in s(permstep(8, ["bd", "sn"], "<0 0.5 1>")).

    With 0 in the pattern they all get about the same number of steps, and the closer it is to 1,
    the more uneven it becomes.
    """
    average = n / len(values)
    lengths = [
        [b - a for a, b in zip((0, *cuts), (*cuts, n))] for cuts in combinations(range(1, n), len(values) - 1)
    ]
    lengths.sort(key=lambda xs: sum(abs(average - x) for x in xs))

    def build(x):
        chosen = lengths[floor(x * (len(lengths) - 1))]
        return seq(*(pure(v) for v, times in zip(values, chosen) for _ in range(times)))

    return numbers(pat).segment(1).both_bind(build)


def lindenmayer(n: int, rules: str, start: str) -> str:
    """Rewrites a text n times with rules such as "a:b,b:ab". Useful with step."""
    table = {rule[0]: rule[1:].replace(":", "") for rule in rules.split(",") if rule}
    for _ in range(n):
        start = "".join(table.get(c, c) for c in start)
    return start


# ── Transforms of transforms ──────────────────────────


@transform
def spread(pat: Pattern, f: Callable[[Any], Any], *values: Any) -> Pattern:
    """Uses the next value for a transform each cycle, as in spread(fast, 1, 2, 1.5)."""
    return cat(*(as_transform(f(v))(pat) for v in unpack(values)))


@transform
def fastspread(pat: Pattern, f: Callable[[Any], Any], *values: Any) -> Pattern:
    """Like spread, but with all of the values in one cycle."""
    return seq(*(as_transform(f(v))(pat) for v in unpack(values)))


@transform
def spreadf(pat: Pattern, *fs: Any) -> Pattern:
    """Applies the next transform each cycle, as in spreadf(rev, fast(2))."""
    return cat(*(as_transform(f)(pat) for f in unpack(fs)))


@transform
def spread_choose(pat: Pattern, f: Callable[[Any], Any], *values: Any) -> Pattern:
    """Like spread, but picks one of the values at random each cycle."""
    return cycle_choose(*unpack(values)).both_bind(lambda v: as_transform(f(v))(pat))


def const(pat: Any) -> Transform:
    """A transform that plays another pattern instead, as in every(4, const(s("bd*4")))."""
    return Transform(lambda _: reify(pat), "const(...)")


__all__ = [
    "bite", "chunk", "chunk_back", "const", "degrade", "fastspread", "lindenmayer", "linger", "loop_first",
    "palindrome", "permstep", "ply", "ply_with", "quantise", "rangex", "rib", "ribbon", "rot", "scramble",
    "shuffle", "slowstripe", "snowball", "soak", "space_out", "spread", "spread_choose", "spreadf", "stripe",
    "stutter", "time_loop", "trunc", "undegrade_by",
]
