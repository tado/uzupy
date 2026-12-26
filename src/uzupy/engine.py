"""時計とスケジューラー。d1 << パターン で鳴らす。

50 ミリ秒ごとに、次の 50 ミリ秒ぶんのイベントをパターンに問い合わせ、
鳴らす時刻を付けて出力へ渡す。実際の発音は出力側が時刻どおりに行う。
"""

from __future__ import annotations

import sys
import threading
import time
from collections.abc import Callable
from fractions import Fraction
from math import floor
from typing import Any

from .core.pattern import Hap, Pattern, reify, silence
from .outputs.superdirt import SuperDirt

TICK = 0.05
DEFAULT_CPS = 0.5625  # Tidal の初期値


class Clock:
    """実時間とサイクルを対応させる。テンポを変えても位置は飛ばない。"""

    def __init__(self, cps: float = DEFAULT_CPS, now: Callable[[], float] = time.perf_counter):
        self.now, self.cps = now, cps
        self._time, self._cycle = now(), 0.0

    def cycle_at(self, t: float) -> float:
        return self._cycle + (t - self._time) * self.cps

    def time_at(self, cycle: float) -> float:
        return self._time + (cycle - self._cycle) / self.cps

    def set_cps(self, cps: float, cycle: float) -> None:
        """cycle の位置からテンポを変える。"""
        self._time, self._cycle, self.cps = self.time_at(cycle), cycle, cps


def _report(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


class Engine:
    def __init__(
        self,
        output: Any = None,
        clock: Clock | None = None,
        wall: Callable[[], float] = time.time,
        report: Callable[[str], None] = _report,
    ):
        self.output = output or SuperDirt()
        self.clock = clock or Clock()
        self.report = report
        self._wall = wall
        self._lock = threading.RLock()
        self._patterns: dict[int, Pattern] = {}
        self._muted: set[int] = set()
        self._errors: dict[int, str] = {}
        self._position = Fraction(0)
        self._thread: threading.Thread | None = None

    # ── 演奏の操作 ───────────────────────────────────

    def play(self, number: int, pattern: Any) -> None:
        """パターンを差し替える。間違いがあれば例外を出し、前のパターンを鳴らし続ける。"""
        pattern = reify(pattern)
        begin = Fraction(floor(self._position))
        for hap in pattern.query(begin, begin + 1):
            _check(hap)
        with self._lock:
            self._patterns[number] = pattern
            self._errors.pop(number, None)

    def hush(self) -> None:
        with self._lock:
            self._patterns.clear()

    def mute(self, number: int, on: bool) -> None:
        with self._lock:
            (self._muted.add if on else self._muted.discard)(number)

    def set_cps(self, cps: float) -> None:
        if not cps > 0:
            raise ValueError("テンポは 0 より大きい値にしてください")
        with self._lock:
            self.clock.set_cps(float(cps), float(self._position))

    # ── スケジューラー ────────────────────────────────

    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="uzupy", daemon=True)
            self._thread.start()

    def _run(self) -> None:
        self._announce_output()
        wake = self.clock.now()
        while True:
            try:
                self.tick()
            except Exception as e:  # 演奏を止めないため、ここでは何が起きても続ける
                self.report(f"エンジンのエラー: {type(e).__name__}: {e}")
            wake = max(wake + TICK, self.clock.now())
            time.sleep(max(0.0, wake - self.clock.now()))

    def connect(self, output: Any) -> None:
        """出力先を変える。"""
        self.output = output
        if self._thread:
            self._announce_output()

    def _announce_output(self) -> None:
        """出力先が動いているかを、演奏を待たせずに確かめて知らせる。"""
        output = self.output
        if not hasattr(output, "is_running"):
            return

        def check() -> None:
            running = output.is_running()
            if output is not self.output:  # 確かめている間に出力先が変わった
                return
            place = "{}:{}".format(*output.address)
            self.report(
                f"SuperDirt につながりました ({place})"
                if running
                else f"SuperDirt から返事がありません ({place})。"
                "SuperCollider で SuperDirt を起動すると、このまま音が出ます"
            )

        threading.Thread(target=check, daemon=True).start()

    def tick(self) -> None:
        """前回の続きから、今 + TICK までのイベントを送る。"""
        with self._lock:
            now, clock = self.clock.now(), self.clock
            end = _exact(clock.cycle_at(now + TICK))
            begin = self._position
            if clock.time_at(float(begin)) < now - 2 * TICK:
                # スリープ明けなど。過ぎた分をまとめて鳴らさず、今の位置へ飛ぶ。
                begin = _exact(clock.cycle_at(now))
            if end <= begin:
                return
            self._position = end
            offset = self._wall() - now
            events = []
            for number, pattern in self._patterns.items():
                if number in self._muted:
                    continue
                try:
                    events += self._events(number, pattern, begin, end, offset)
                except Exception as e:
                    self._report_once(number, e)
        if events:
            self.output.send(events)

    def _events(self, number, pattern, begin, end, offset):
        out, clock = [], self.clock
        for hap in pattern.query(begin, end):
            if not hap.has_onset():
                continue
            _check(hap)
            start, stop = map(float, hap.whole)
            value = {
                "cps": clock.cps,
                "cycle": start,
                "delta": (stop - start) / clock.cps,
                "orbit": number - 1,
                **hap.value,
            }
            nudge = float(value.pop("nudge", 0))
            out.append((clock.time_at(start) + offset + nudge, value))
        return out

    def _report_once(self, number: int, error: Exception) -> None:
        text = f"d{number}: {type(error).__name__}: {error}"
        if self._errors.get(number) != text:
            self._errors[number] = text
            self.report(text)


def _exact(cycle: float) -> Fraction:
    """問い合わせの境目。分母を小さくして計算を軽くする。"""
    return Fraction(round(cycle * 65536), 65536)


def _check(hap: Hap) -> None:
    if not isinstance(hap.value, dict):
        raise TypeError(
            f"音の指定がありません: {hap.value!r}。s(...) か note(...) で始めてください"
        )


# ── ライブコーディング用の窓口 ─────────────────────────────

_engine: Engine | None = None


def engine() -> Engine:
    """演奏中のエンジン。最初に使うときに動き始める。"""
    global _engine
    if _engine is None:
        _engine = Engine()
        _engine.start()
    return _engine


def use(new: Engine) -> None:
    """エンジンを差し替える（テストや別の出力先のため）。"""
    global _engine
    _engine = new


class Slot:
    """d1 << s("bd sn") のように使う。"""

    def __init__(self, number: int):
        self.number = number

    def __lshift__(self, pattern: Any) -> None:
        engine().play(self.number, pattern)

    def silence(self) -> None:
        """止める。"""
        engine().play(self.number, silence)

    def mute(self) -> None:
        """一時的に消す。"""
        engine().mute(self.number, True)

    def unmute(self) -> None:
        engine().mute(self.number, False)

    def __repr__(self) -> str:
        return f"<d{self.number}>"


d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12 = (Slot(i) for i in range(1, 13))


def hush() -> None:
    """すべて止める。"""
    engine().hush()


def setcps(cps: float) -> None:
    """テンポを 1 秒あたりのサイクル数で指定する。setcps(135/60/4) で BPM 135。"""
    engine().set_cps(cps)


def superdirt(host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2) -> None:
    """SuperDirt の場所や先読みの長さを変える。"""
    engine().connect(SuperDirt(host, port, latency))


__all__ = [*(f"d{i}" for i in range(1, 13)), "hush", "setcps", "superdirt"]
