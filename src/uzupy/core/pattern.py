"""時間・イベント・パターン。

パターンは「時間範囲 (begin, end) を渡すとイベントの一覧を返す関数」。
時間はサイクル単位の Fraction なので、何サイクル進んでも誤差がたまらない。
振る舞いは Tidal 1.10 に合わせている（tests/golden で照合）。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from fractions import Fraction
from math import floor
from typing import Any

Span = tuple[Fraction, Fraction]


def to_time(x: Any) -> Fraction:
    """数値を時間にする。1/3 や 0.1 のような float も、意図どおりの分数に直す。"""
    if isinstance(x, float):
        return Fraction(x).limit_denominator(1_000_000)
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    raise TypeError(f"時間には数値が必要です: {x!r}")


def sect(a: Span, b: Span) -> Span | None:
    """2 つの時間範囲の重なり。端が触れているだけなら None。"""
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    if lo > hi:
        return None
    if lo == hi and ((lo == a[1] and a[0] < a[1]) or (lo == b[1] and b[0] < b[1])):
        return None
    return (lo, hi)


class Hap:
    """1 つのイベント。

    whole は本来の長さ、part は問い合わせた範囲に入った部分。
    sine のような連続信号では whole が None になる。
    """

    __slots__ = ("whole", "part", "value")

    def __init__(self, whole: Span | None, part: Span, value: Any):
        self.whole, self.part, self.value = whole, part, value

    @property
    def span(self) -> Span:
        return self.whole or self.part

    def has_onset(self) -> bool:
        """イベントの始まりを含むか。音を鳴らすのは始まりを含むときだけ。"""
        return self.whole is not None and self.whole[0] == self.part[0]

    def __repr__(self) -> str:
        w = "~" if self.whole is None else f"{self.whole[0]}>{self.whole[1]}"
        frag = "" if self.whole in (None, self.part) else f" [{self.part[0]}>{self.part[1]}]"
        v = self.value
        if isinstance(v, dict):
            v = ", ".join(f"{k}: {x!r}" for k, x in v.items())
        return f"({w}){frag} | {v}"


Query = Callable[[Fraction, Fraction], list[Hap]]


class Pattern:
    __slots__ = ("query",)

    def __init__(self, query: Query):
        self.query = query

    def __call__(self, begin: Any, end: Any) -> list[Hap]:
        """begin から end までのイベントを返す（確認用）。"""
        return self.query(to_time(begin), to_time(end))

    def __repr__(self) -> str:
        haps = sorted(self(0, 1), key=lambda h: h.part)
        return "\n".join(map(repr, haps)) or "(最初のサイクルにイベントはありません)"

    # ── 値と時間の基本操作 ──────────────────────────────

    def fmap(self, f: Callable[[Any], Any]) -> Pattern:
        """すべての値に f を適用する。"""
        return Pattern(lambda b, e: [Hap(h.whole, h.part, f(h.value)) for h in self.query(b, e)])

    def filter_values(self, test: Callable[[Any], bool]) -> Pattern:
        return Pattern(lambda b, e: [h for h in self.query(b, e) if test(h.value)])

    def _split(self) -> Pattern:
        """問い合わせをサイクルの境目で分ける。"""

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

    # ── パターンのパターンをまとめる ──────────────────────

    def inner_bind(self, f: Callable[[Any], Pattern]) -> Pattern:
        """長さは内側のパターンから取る。引数をパターンにするときに使う。"""

        def q(b, e):
            out = []
            for o in self.query(b, e):
                for i in f(o.value).query(*o.part):
                    if (p := sect(o.part, i.part)) is not None:
                        out.append(Hap(i.whole, p, i.value))
            return out

        return Pattern(q)

    def both_bind(self, f: Callable[[Any], Pattern]) -> Pattern:
        """長さは外側と内側の重なりから取る。"""

        def q(b, e):
            out = []
            for o in self.query(b, e):
                for i in f(o.value).query(*o.part):
                    w = None
                    if o.whole and i.whole and (w := sect(o.whole, i.whole)) is None:
                        continue
                    if (p := sect(o.part, i.part)) is not None:
                        out.append(Hap(w, p, i.value))
            return out

        return Pattern(q)

    # ── 2 つのパターンを組み合わせる ───────────────────────

    def combine(self, other: Any, f: Callable[[Any, Any], Any], how: str = "left") -> Pattern:
        """how はリズムをどちらから取るか: left (|+), right (+|), both (|+|)。"""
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
        raise ValueError(f"how は left, right, both のどれかです: {how!r}")

    def set(self, other: Any, how: str = "left") -> Pattern:
        """Tidal の #。同じ名前の値は右側で上書きする。"""
        return self.combine(other, _union(lambda a, b: b), how)

    def add(self, other: Any, how: str = "left") -> Pattern:
        """Tidal の |+（how="both" で |+|）。"""
        return self.combine(other, _union(lambda a, b: a + b), how)

    def sub(self, other: Any, how: str = "left") -> Pattern:
        """Tidal の |-。"""
        return self.combine(other, _union(lambda a, b: a - b), how)

    def mul(self, other: Any, how: str = "left") -> Pattern:
        """Tidal の |*。"""
        return self.combine(other, _union(lambda a, b: a * b), how)

    def div(self, other: Any, how: str = "left") -> Pattern:
        """Tidal の |/。"""
        return self.combine(other, _union(lambda a, b: a / b), how)

    __add__, __sub__, __mul__, __truediv__ = add, sub, mul, div

    def __radd__(self, other: Any) -> Pattern:
        return reify(other).add(self)

    def __rmul__(self, other: Any) -> Pattern:
        return reify(other).mul(self)

    # ── 変形関数 ────────────────────────────────────

    def fast(self, n: Any) -> Pattern:
        """n 倍速くする。"""
        return _with_arg(n, self._fast)

    def slow(self, n: Any) -> Pattern:
        """n 倍遅くする。"""
        return _with_arg(n, lambda x: self._fast(1 / to_time(x)) if x else silence)

    def early(self, t: Any) -> Pattern:
        """t サイクル早める。Tidal の <~。"""
        return _with_arg(t, self._early)

    def late(self, t: Any) -> Pattern:
        """t サイクル遅らせる。Tidal の ~>。"""
        return _with_arg(t, lambda x: self._early(-to_time(x)))

    def rev(self) -> Pattern:
        """サイクルごとに逆順にする。"""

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

    def every(self, n: Any, f: Any) -> Pattern:
        """n サイクルに 1 回だけ f を適用する。"""
        changed = as_transform(f)(self)

        def each(k):
            if k <= 0:
                return self
            return Pattern(lambda b, e: (changed if floor(b) % k == 0 else self).query(b, e))._split()

        return _with_arg(n, each)

    def off(self, t: Any, f: Any) -> Pattern:
        """t サイクル遅らせて f を適用したものを重ねる。"""
        return stack(self, as_transform(f)(self.late(t)))

    def superimpose(self, f: Any) -> Pattern:
        """f を適用したものを重ねる。"""
        return stack(self, as_transform(f)(self))

    def jux(self, f: Any) -> Pattern:
        """元の音を左、f を適用した音を右から鳴らす。pan があれば、右だけ 1 ずらす。"""

        def panned(offset):
            return self.fmap(lambda v: {**v, "pan": v["pan"] + offset if "pan" in v else offset})

        return stack(panned(0.0), as_transform(f)(panned(1.0)))

    def degrade_by(self, amount: Any) -> Pattern:
        """amount の割合でイベントをランダムに抜く。"""
        return _with_arg(amount, lambda x: self._keep_random(lambda r: r >= x))

    def sometimes_by(self, amount: Any, f: Any) -> Pattern:
        """amount の割合のイベントにだけ f を適用する。"""
        chosen = _with_arg(amount, lambda x: self._keep_random(lambda r: r < x))
        return stack(self.degrade_by(amount), as_transform(f)(chosen))

    def sometimes(self, f: Any) -> Pattern:
        """半分のイベントにだけ f を適用する。"""
        return self.sometimes_by(0.5, f)

    def _keep_random(self, test: Callable[[float], bool], seed: int = 0) -> Pattern:
        from .signal import rand

        source = rand._early(Fraction(seed, 10000)) if seed else rand
        return (
            self.combine(source, lambda v, r: (v, r))
            .filter_values(lambda vr: test(vr[1]))
            .fmap(lambda vr: vr[0])
        )

    # ── 連続信号向け ─────────────────────────────────

    def range(self, lo: Any, hi: Any) -> Pattern:
        """0〜1 の値を lo〜hi に広げる。"""
        bounds = reify(lo).combine(hi, lambda a, b: (a, b), "both")
        return self.combine(bounds, lambda v, r: r[0] + v * (r[1] - r[0]))

    def segment(self, n: Any) -> Pattern:
        """1 サイクルを n 個に区切って値を取り出す。"""
        return pure(None).fast(n).combine(self, lambda _, v: v)


def _with_arg(arg: Any, f: Callable[[Any], Pattern]) -> Pattern:
    """引数が数値ならそのまま、文字列やパターンなら時間とともに変わる引数として使う。"""
    if isinstance(arg, (int, float, Fraction)):
        return f(arg)
    return reify(arg).inner_bind(f)


def _union(op: Callable[[Any, Any], Any]) -> Callable[[Any, Any], Any]:
    """コントロール同士は名前ごとに、数値同士は直接 op を適用する。"""

    def f(a, b):
        da, db = isinstance(a, dict), isinstance(b, dict)
        if da and db:
            return {**a, **{k: op(a[k], v) if k in a else v for k, v in b.items()}}
        if da or db:
            raise TypeError(
                f"{a!r} と {b!r} は組み合わせられません。"
                "note(...) や gain(...) のように名前を付けてください"
            )
        return op(a, b)

    return f


def as_transform(f: Any) -> Callable[[Pattern], Pattern]:
    """every や jux に渡された f を関数にする。room(0.9) のようなパターンは # room 0.9 と同じ。"""
    if isinstance(f, Pattern):
        return lambda p: p.set(f)
    if callable(f):
        return f
    raise TypeError(f"rev や fast(2) のような変形が必要です: {f!r}")


silence = Pattern(lambda b, e: [])


def pure(value: Any) -> Pattern:
    """1 サイクルに 1 回、value を返す。"""

    def q(b, e):
        c = floor(b)
        return [Hap((Fraction(c), Fraction(c + 1)), (b, e), value)]

    return Pattern(q)._split()


def reify(x: Any) -> Pattern:
    """文字列はミニ記法として、そのほかの値は 1 サイクル 1 個のパターンとして扱う。"""
    if isinstance(x, Pattern):
        return x
    if isinstance(x, str):
        from ..mini import mini

        return mini(x)
    return pure(x)


def stack(*pats: Any) -> Pattern:
    """同時に鳴らす。"""
    ps = [reify(p) for p in pats]
    return Pattern(lambda b, e: [h for p in ps for h in p.query(b, e)])


def cat(*pats: Any) -> Pattern:
    """1 サイクルずつ順番に鳴らす。"""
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
    """(長さの比, パターン) を 1 サイクルに並べる。"""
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
    """1 サイクルに等間隔で並べる。"""
    return timecat(*((1, p) for p in pats))


def bjorklund(k: int, n: int) -> list[bool]:
    """n 個のうち k 個をなるべく均等に置く。k が負なら反転する。"""
    if n <= 0:
        return []
    if k < 0:
        return [not x for x in bjorklund(-k, n)]
    if k == 0 or k >= n:
        return [k > 0] * n
    a, b = [[True]] * k, [[False]] * (n - k)
    while len(b) > 1:
        m = min(len(a), len(b))
        rest = a[m:] or b[m:]
        a, b = [x + y for x, y in zip(a, b)], rest
    return [bit for group in a + b for bit in group]


def euclid(pat: Pattern, k: Any, n: Any, rotation: Any = 0) -> Pattern:
    """ユークリッドリズム。ミニ記法の bd(3,8,2) と同じ。"""

    def one(k, n, r):
        if n <= 0:
            return silence
        steps = seq(*(pat if on else silence for on in bjorklund(int(k), int(n))))
        return steps._early(Fraction(int(r), int(n))) if r else steps

    return _with_arg(k, lambda kv: _with_arg(n, lambda nv: _with_arg(rotation, lambda rv: one(kv, nv, rv))))


__all__: Iterable[str] = [
    "Hap", "Pattern", "cat", "pure", "seq", "silence", "stack", "timecat",
]
