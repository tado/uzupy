"""The clock and scheduler. Play with d1 << pattern.

Every 50 ms it asks the patterns for the next 50 ms of events and hands them to the
output with the time each should sound. The output is what plays them exactly on time.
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
DEFAULT_CPS = 0.5625  # Tidal's default


class Clock:
    """Maps real time to cycles. Changing the tempo does not make the position jump."""

    def __init__(self, cps: float = DEFAULT_CPS, now: Callable[[], float] = time.perf_counter):
        self.now, self.cps = now, cps
        self._time, self._cycle = now(), 0.0

    def cycle_at(self, t: float) -> float:
        return self._cycle + (t - self._time) * self.cps

    def time_at(self, cycle: float) -> float:
        return self._time + (cycle - self._cycle) / self.cps

    def set_cps(self, cps: float, cycle: float) -> None:
        """Changes the tempo from the given cycle on."""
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

    # ── Playing ───────────────────────────────────────

    def play(self, number: int, pattern: Any) -> None:
        """Swaps in a pattern. If it has a mistake, raises and keeps the previous one playing."""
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
            raise ValueError("the tempo must be greater than 0")
        with self._lock:
            self.clock.set_cps(float(cps), float(self._position))

    # ── Scheduler ─────────────────────────────────────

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
            except Exception as e:  # whatever happens here, the music must go on
                self.report(f"engine error: {type(e).__name__}: {e}")
            wake = max(wake + TICK, self.clock.now())
            time.sleep(max(0.0, wake - self.clock.now()))

    def connect(self, output: Any) -> None:
        """Changes the output."""
        self.output = output
        if self._thread:
            self._announce_output()

    def _announce_output(self) -> None:
        """Checks whether the output is running and reports it, without holding up the music."""
        output = self.output
        if not hasattr(output, "is_running"):
            return

        def check() -> None:
            running = output.is_running()
            if output is not self.output:  # the output changed during the check
                return
            place = "{}:{}".format(*output.address)
            self.report(
                f"Connected to SuperDirt ({place})"
                if running
                else f"No reply from SuperDirt ({place}). "
                "Start SuperDirt in SuperCollider and you will hear the music"
            )

        threading.Thread(target=check, daemon=True).start()

    def tick(self) -> None:
        """Sends the events from where the last tick ended up to now + TICK."""
        with self._lock:
            now, clock = self.clock.now(), self.clock
            end = _exact(clock.cycle_at(now + TICK))
            begin = self._position
            # Events sound this much later than their time, so for that long they can still be sent.
            latency = getattr(self.output, "latency", 0.0)
            if clock.time_at(float(begin)) < now - max(latency, 2 * TICK):
                # For example after sleep. Skip what is too late instead of playing everything missed at once.
                begin = _exact(clock.cycle_at(now - latency))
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
    """A query boundary. A small denominator keeps the arithmetic cheap."""
    return Fraction(round(cycle * 65536), 65536)


def _check(hap: Hap) -> None:
    if not isinstance(hap.value, dict):
        raise TypeError(
            f"no sound specified: {hap.value!r}. Start with s(...) or note(...)"
        )


# ── The live coding interface ─────────────────────────

_engine: Engine | None = None


def engine() -> Engine:
    """The running engine. It starts the first time it is used."""
    global _engine
    if _engine is None:
        _engine = Engine()
        _engine.start()
    return _engine


def use(new: Engine) -> None:
    """Replaces the engine (for tests and other outputs)."""
    global _engine
    _engine = new


class Slot:
    """Used as in d1 << s("bd sn")."""

    def __init__(self, number: int):
        self.number = number

    def __lshift__(self, pattern: Any) -> None:
        engine().play(self.number, pattern)

    def silence(self) -> None:
        """Stops it."""
        engine().play(self.number, silence)

    def mute(self) -> None:
        """Silences it for now."""
        engine().mute(self.number, True)

    def unmute(self) -> None:
        engine().mute(self.number, False)

    def __repr__(self) -> str:
        return f"<d{self.number}>"


d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12 = (Slot(i) for i in range(1, 13))


def hush() -> None:
    """Stops everything."""
    engine().hush()


def setcps(cps: float) -> None:
    """Sets the tempo in cycles per second. setcps(135/60/4) is 135 BPM."""
    engine().set_cps(cps)


def superdirt(host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2) -> None:
    """Changes where SuperDirt is and how far ahead events are sent."""
    engine().connect(SuperDirt(host, port, latency))


__all__ = [*(f"d{i}" for i in range(1, 13)), "hush", "setcps", "superdirt"]
