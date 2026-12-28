"""The scheduler. Play with d1 << pattern.

Every 50 ms it asks the patterns for the next 50 ms of events and hands them to the
output with the time each should sound. The output is what plays them exactly on time.
"""

from __future__ import annotations

import builtins
import random
import sys
import threading
import time
from collections.abc import Callable
from fractions import Fraction
from math import floor
from typing import Any

from . import settings
from .clock import Clock, LinkClock
from .core.pattern import Hap, Pattern, as_transform, pure, reify, silence
from .core.state import Stateful
from .inputs import ControlInput
from .library.performance import played_at
from .outputs.superdirt import Bus, SuperDirt

TICK = 0.05
JUMP = 0.1  # seconds. Link moves the clock by more than this when it joins other apps
LINK_WAIT = 1.0  # seconds. Link needs about half a second to find other apps
HISTORY = 32  # how many earlier patterns of each slot are kept for transitions
_ORBITS = 12  # d1 to d12 each have an orbit of their own, as in Tidal

Key = int | str  # d1 is 1, and p("drums") is "drums"
Change = Callable[[Fraction, list[Pattern]], Pattern]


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
        self._patterns: dict[Key, Pattern] = {}
        self._history: dict[Key, list[Pattern]] = {}  # as they were written, the newest first
        self._effect: Callable[[Pattern], Pattern] = lambda pattern: pattern
        self._muted: set[Key] = set()
        self._solo: set[Key] = set()
        self._errors: dict[Key, str] = {}
        self._position = Fraction(0)
        self._thread: threading.Thread | None = None

    # ── Playing ───────────────────────────────────────

    def play(self, key: Key, pattern: Any, change: Change | None = None) -> None:
        """Swaps in a pattern. If it has a mistake, raises and keeps the previous one playing.

        change makes a transition. It is given the current cycle and the patterns of this slot,
        the newest first, and returns what to play.
        """
        now = self._position
        new = played_at(reify(pattern), now)
        history = [new, *self._history.get(key, [silence] if change else [])][:HISTORY]
        playing = change(now, history) if change else new
        for p in (new, playing, self._effect(playing)):
            self._try(p)
        with self._lock:
            self._patterns[key], self._history[key] = playing, history
            self._errors.pop(key, None)

    def _try(self, pattern: Pattern) -> None:
        """Raises if there is a mistake in the current cycle."""
        begin = Fraction(floor(self._position))
        for hap in pattern.query(begin, begin + 1):
            _check(hap)

    def all(self, f: Any) -> None:
        """Applies a transform to everything that plays from now on."""
        effect = as_transform(f)
        with self._lock:
            for pattern in self._patterns.values():
                self._try(effect(pattern))
            self._effect = effect

    def once(self, pattern: Any) -> None:
        """Plays one cycle right away. As in Tidal it is a random one, so that ? and rand vary."""
        pattern = self._effect(reify(pattern)._early(random.randrange(8192)))
        haps = [h for h in pattern.query(Fraction(0), Fraction(1)) if _is_sent(h)]
        for hap in haps:
            _check(hap)
        with self._lock:
            self._errors.pop("once", None)
            cps = self.clock.cps
            clock = Clock(cps, self.clock.now)
            events = self._events([("once", h) for h in haps], clock)
            if clock.cps != cps:
                self.set_cps(clock.cps)
        self._send(*events)

    def hush(self) -> None:
        with self._lock:
            for key in self._patterns:
                self._history[key] = [silence, *self._history.get(key, [])][:HISTORY]
            self._patterns.clear()

    def mute(self, key: Key, on: bool) -> None:
        with self._lock:
            (self._muted.add if on else self._muted.discard)(key)

    def unmute_all(self) -> None:
        with self._lock:
            self._muted.clear()

    def solo(self, key: Key, on: bool) -> None:
        """While any slot is solo, only those are heard, even if they are muted. As in Tidal, hush keeps it."""
        with self._lock:
            if on and key not in self._history:  # it would silence everything
                raise ValueError(f"{_name(key)} has not played anything yet")
            (self._solo.add if on else self._solo.discard)(key)

    def unsolo_all(self) -> None:
        with self._lock:
            self._solo.clear()

    def _is_heard(self, key: Key) -> bool:
        return key in self._solo if self._solo else key not in self._muted

    def set_cps(self, cps: float) -> None:
        with self._lock:
            self._follow()
            self.clock.set_cps(cps, float(self._position))

    def set_cycle(self, cycle: Any) -> None:
        """Changes the count of cycles. The music goes on from there without a gap."""
        with self._lock:
            self._follow()
            self._position = _exact(self.clock.renumber(float(self._position), float(cycle)))

    def set_link(self, on: bool) -> None:
        """Plays in time with other apps through Ableton Link, or alone again."""
        with self._lock:
            if on and not isinstance(self.clock, LinkClock):
                self.clock = LinkClock(self.clock, lambda: getattr(self.output, "latency", 0.0), self.report)
            elif not on and isinstance(self.clock, LinkClock):
                self.clock = self.clock.leave()
            else:
                return
            clock = self.clock
        # When Link finds others, it takes over their tempo. A tempo that is set right after this should
        # not be lost that way, so this waits for them. The music goes on in the meantime.
        end = time.monotonic() + LINK_WAIT
        while on and not clock.others() and time.monotonic() < end:
            time.sleep(0.01)
        with self._lock:
            self._follow()

    def _follow(self) -> None:
        """Takes over what other apps have changed.

        When Link joins them, the place in the cycle changes. The music then goes on at the new place,
        since waiting for it or catching up with it would leave a gap or play a lot at once.
        """
        at = self.clock.time_at(float(self._position))
        self.clock.update()
        if abs(self.clock.time_at(float(self._position)) - at) > JUMP:
            self._position = _exact(self.clock.cycle_at(at))

    def cycle(self) -> float:
        """The current time in cycles."""
        with self._lock:
            return self.clock.cycle_at(self.clock.now())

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
            if running and hasattr(output, "find_busses"):
                output.find_busses()

        threading.Thread(target=check, daemon=True).start()

    def tick(self) -> None:
        """Sends the events from where the last tick ended up to now + TICK."""
        with self._lock:
            self._follow()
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
            haps = []
            for key, pattern in self._patterns.items():
                if not self._is_heard(key):
                    continue
                try:
                    haps += [(key, h) for h in self._effect(pattern).query(begin, end) if _is_sent(h)]
                except Exception as e:
                    self._report_once(key, e)
            events = self._events(haps, clock)
        self._send(*events)

    def _send(self, sounds: list[tuple[float, dict[str, Any]]], busses: list[tuple[float, int, Any]]) -> None:
        if busses:
            self.output.set_busses(busses)
        if sounds:
            self.output.send(sounds)

    def _events(self, haps: list[tuple[Key, Hap]], clock: Clock) -> tuple[list, list]:
        """Works out what to send, in the order of the sound, since counters and the tempo depend on it."""
        out, busses, offset = [], [], self._wall() - clock.now()
        for key, hap in sorted(haps, key=lambda x: x[1].part[0]):
            try:
                _check(hap)
                values = hap.value if hap.has_onset() else _bus_values(hap.value)
                sound: dict[str, Any] = {}
                for name, v in values.items():
                    v = v.advance() if isinstance(v, Stateful) else v
                    sound.update(v if isinstance(v, dict) else {name: v})
                for name in [name for name in sound if name.startswith("^")]:
                    bus = Bus(sound.pop(name))
                    if (v := sound.get(name[1:])) is not None:
                        at = clock.time_at(float(hap.part[0])) + offset + float(sound.get("nudge", 0))
                        busses.append((at, int(bus), v))
                    sound[name[1:]] = bus
                if not hap.has_onset():
                    continue
                start, stop = map(float, hap.whole)
                if "cps" in sound:
                    clock.set_cps(sound["cps"], start)
                    if len(sound) == 1:  # only there to change the tempo
                        continue
                value = {"cps": clock.cps, "cycle": start, "delta": (stop - start) / clock.cps}
                if isinstance(key, int) and 1 <= key <= _ORBITS:
                    value["orbit"] = key - 1
                value.update(sound)
                nudge = float(value.pop("nudge", 0))
                out.append((clock.time_at(start) + offset + nudge, value))
            except Exception as e:
                self._report_once(key, e)
        return out, busses

    def _report_once(self, key: Key, error: Exception) -> None:
        text = f"{key if key == 'once' else _name(key)}: {type(error).__name__}: {error}"
        if self._errors.get(key) != text:
            self._errors[key] = text
            self.report(text)


def _exact(cycle: float) -> Fraction:
    """A query boundary. A small denominator keeps the arithmetic cheap."""
    return Fraction(round(cycle * 65536), 65536)


def _is_sent(hap: Hap) -> bool:
    """Sounds are sent when they start, and values for a bus whenever they change."""
    return hap.has_onset() or (isinstance(hap.value, dict) and any(name.startswith("^") for name in hap.value))


def _bus_values(value: dict[str, Any]) -> dict[str, Any]:
    return {name: v for name, v in value.items() if name.startswith("^") or f"^{name}" in value or name == "nudge"}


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
        try:
            chosen = settings.read()
        except Exception as e:  # uzupy can play without them
            chosen = settings.Settings()
            _report(f"The settings are not used: {e}")
        _engine = Engine(clock=Clock(beats=chosen.beats_per_cycle))
        _engine.start()
        ControlInput(_engine.report).start()
        if chosen.link:
            try:
                _engine.set_link(True)
            except Exception as e:  # nor does it need Link to play
                _engine.report(f"Link stays off: {e}")
    return _engine


def use(new: Engine) -> None:
    """Replaces the engine (for tests and other outputs)."""
    global _engine
    _engine = new


class Slot:
    """Used as in d1 << s("bd sn") and p("drums") << s("bd sn")."""

    def __init__(self, key: Key):
        self.key = key

    def __lshift__(self, pattern: Any) -> None:
        engine().play(self.key, pattern)

    def silence(self) -> None:
        """Stops it."""
        engine().play(self.key, silence)

    def mute(self) -> None:
        """Silences it for now."""
        engine().mute(self.key, True)

    def unmute(self) -> None:
        engine().mute(self.key, False)

    def solo(self) -> None:
        """Silences all others for now. Several slots can be solo at once."""
        engine().solo(self.key, True)

    def unsolo(self) -> None:
        engine().solo(self.key, False)

    def __repr__(self) -> str:
        return f"<{_name(self.key)}>"


def _name(key: Key) -> str:
    return f"d{key}" if key in range(1, _SLOTS + 1) else f"p({key!r})"


_SLOTS = 16
d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12, d13, d14, d15, d16 = map(Slot, range(1, _SLOTS + 1))


def p(name: Any) -> Slot:
    """A slot with any name or number, as in p("drums") << s("bd sn"). p(1) is the same as d1."""
    if isinstance(name, Slot):
        return name
    if isinstance(name, str) and name.isdecimal():
        return Slot(int(name))
    if isinstance(name, (int, str)):
        return Slot(name)
    raise TypeError(f'expected a name or a number, as in p("drums"): {name!r}')


class _Once:
    """Plays one cycle of a pattern right away, as in once << s("trump")."""

    def __lshift__(self, pattern: Any) -> None:
        engine().once(pattern)

    def __repr__(self) -> str:
        return "<once>"


once = asap = _Once()


def hush() -> None:
    """Stops everything."""
    engine().hush()


def unmute_all() -> None:
    """Brings back everything that was muted."""
    engine().unmute_all()


def unsolo_all() -> None:
    """Ends every solo, so that all slots are heard again."""
    engine().unsolo_all()


def panic() -> None:
    """Stops everything, including the sounds that are still ringing in SuperDirt."""
    hush()
    # A little later than now, so that it comes after the events that were already sent.
    once << pure({"s": "superpanic", "nudge": 2 * TICK})


def setcps(cps: float) -> None:
    """Sets the tempo in cycles per second. setcps(135/60/4) is 135 BPM."""
    engine().set_cps(cps)


def getcps() -> float:
    """The tempo in cycles per second."""
    return engine().clock.cps


def setbpm(bpm: float) -> None:
    """Sets the tempo in beats per minute. A cycle has 4 beats unless the settings say otherwise."""
    setcps(bpm / 60 / engine().clock.beats)


def getbpm() -> float:
    """The tempo in beats per minute."""
    return round(getcps() * 60 * engine().clock.beats, 3)


def enable_link() -> None:
    """Plays in time with Ableton Live and other apps on the network that use Ableton Link."""
    engine().set_link(True)


def disable_link() -> None:
    """Goes on alone, with the same tempo."""
    engine().set_link(False)


def set_cycle(cycle: Any) -> None:
    """Changes the count of cycles, for example to jump to another part of a piece."""
    engine().set_cycle(cycle)


def reset_cycles() -> None:
    """Starts to count the cycles from 0 again."""
    set_cycle(0)


def getnow() -> float:
    """The current time in cycles."""
    return engine().cycle()


def all(f: Any) -> Any:
    """Applies a transform to everything, as in all(hurry(2)) or all(lpf(500)). all(id) takes it away.

    With a list or the like it is still Python's own all.
    """
    if not callable(f) and not isinstance(f, Pattern):
        return builtins.all(f)
    engine().all(f)


def superdirt(host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2) -> None:
    """Changes where SuperDirt is and how far ahead events are sent."""
    engine().connect(SuperDirt(host, port, latency))


__all__ = [
    *(f"d{i}" for i in range(1, _SLOTS + 1)),
    "all", "asap", "disable_link", "enable_link", "getbpm", "getcps", "getnow", "hush", "once", "p", "panic",
    "reset_cycles", "set_cycle", "setbpm", "setcps", "superdirt", "unmute_all", "unsolo_all",
]
