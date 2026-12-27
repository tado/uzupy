"""Maps real time to cycles, alone or together with other apps through Ableton Link."""

from __future__ import annotations

import time
from collections.abc import Callable

DEFAULT_CPS = 0.5625  # Tidal's default
BEATS = 4  # Tidal's default for the beats in a cycle


class Clock:
    """Maps real time to cycles. Changing the tempo does not make the position jump."""

    def __init__(
        self, cps: float = DEFAULT_CPS, now: Callable[[], float] = time.perf_counter, beats: float = BEATS
    ):
        self.now, self.cps, self.beats = now, cps, beats
        self._time, self._cycle = now(), 0.0

    def cycle_at(self, t: float) -> float:
        return self._cycle + (t - self._time) * self.cps

    def time_at(self, cycle: float) -> float:
        return self._time + (cycle - self._cycle) / self.cps

    def set_cps(self, cps: float, cycle: float) -> None:
        """Changes the tempo from the given cycle on."""
        if not cps > 0:
            raise ValueError("the tempo must be greater than 0")
        self._time, self._cycle, self.cps = self.time_at(cycle), cycle, float(cps)

    def renumber(self, old: float, new: float) -> float:
        """Makes the time of the cycle old the time of the cycle new. Returns the cycle it then has at that time."""
        self._time, self._cycle = self.time_at(old), new
        return new

    def update(self) -> None:
        """Takes over what other apps have changed. A clock of its own has nothing to do here."""


class LinkClock(Clock):
    """Shares its tempo and the place in the cycle with the other apps in a Link session.

    Link says when a beat is heard. Events are heard some time after they are due (ahead),
    so this clock is early by that much.
    """

    def __init__(self, clock: Clock, ahead: Callable[[], float], report: Callable[[str], None]):
        # Not from the package link, since a file of the user's with the name link.py would be loaded instead.
        from _link import Link

        self.now, self.cps, self.beats, self._ahead, self._report = clock.now, clock.cps, clock.beats, ahead, report
        self._link, self._peers = Link(self._bpm(clock.cps)), 0
        self._compare_clocks()
        state = self._link.captureAppSessionState()
        state.forceBeatAtTime(clock.cycle_at(self._time) * self.beats, self._link_time(self._time), self.beats)
        self._link.commitAppSessionState(state)
        self._link.enabled = True
        self.update()
        report("Link is on. Looking for other apps")

    def leave(self) -> Clock:
        """Returns a clock that goes on alone from here."""
        self._link.enabled = False
        clock = Clock(self.cps, self.now, self.beats)
        clock._time, clock._cycle = self._time, self._cycle
        self._report("Link is off")
        return clock

    def update(self) -> None:
        self._compare_clocks()
        state = self._link.captureAppSessionState()
        if not _is_same(state.tempo(), self.cps * 60 * self.beats):
            self.cps = state.tempo() / 60 / self.beats
        self._cycle = state.beatAtTime(self._link_time(self._time), self.beats) / self.beats
        if (peers := self.others()) != self._peers:
            self._peers = peers
            others = "1 other app" if peers == 1 else f"{peers or 'no'} other apps"
            self._report(f"Link: connected to {others}")

    def others(self) -> int:
        """The number of other apps in the session."""
        return self._link.numPeers()

    def set_cps(self, cps: float, cycle: float) -> None:
        """Changes the tempo of all apps in the session."""
        state, bpm = self._link.captureAppSessionState(), self._bpm(cps)
        # A pattern with cps sets the same tempo again and again. Others only need to know when it changes.
        if not _is_same(bpm, state.tempo()):
            state.setTempo(bpm, self._link_time(self.time_at(cycle)))
            self._link.commitAppSessionState(state)
            self.cps = float(cps)
            self.update()

    def renumber(self, old: float, new: float) -> float:
        """With other apps, the place in the cycle stays the same. The new cycle then starts up to one cycle later."""
        at = self.time_at(old)
        state = self._link.captureAppSessionState()
        state.requestBeatAtTime(new * self.beats, self._link_time(at), self.beats)
        self._link.commitAppSessionState(state)
        self.update()
        return self.cycle_at(at)

    def _compare_clocks(self) -> None:
        """Finds out what Link's clock says now. The two could drift apart, so this is done again and again."""
        clock = self._link.clock()
        readings = ((self.now(), clock.micros(), self.now()) for _ in range(3))
        before, self._micros, after = min(readings, key=lambda r: r[2] - r[0])
        self._time = (before + after) / 2

    def _link_time(self, t: float) -> int:
        """When an event that is due at t is heard, on Link's clock."""
        return self._micros + round((t - self._time + self._ahead()) * 1e6)

    def _bpm(self, cps: float) -> float:
        bpm = cps * 60 * self.beats
        if not 20 <= bpm <= 999:
            raise ValueError(
                f"with Link, the tempo must be from 20 to 999 beats per minute: {bpm:g}. "
                "For any other tempo, run disable_link() first"
            )
        return bpm


def _is_same(bpm: float, other: float) -> bool:
    """Link rounds a beat to whole microseconds, so 135 comes back as 135.000135."""
    return round(60e6 / bpm) == round(60e6 / other)
