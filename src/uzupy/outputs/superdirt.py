"""Sends /dirt/play to SuperDirt in the same format as Tidal."""

from __future__ import annotations

import socket
from typing import Any

from . import osc

# Sent as integers, as Tidal does. All other numbers are sent as floats.
_INTEGERS = {"cut", "channel", "orbit", "octave"}
# macOS limits a UDP packet to 9216 bytes.
_MAX_BYTES = 8000


class SuperDirt:
    def __init__(self, host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2):
        self.address, self.latency = (host, port), latency
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send(self, events: list[tuple[float, dict[str, Any]]]) -> None:
        """Sends a list of (time to sound, values).

        Events at the same time go into one bundle. Sent one by one, the delays would add up
        while Python is busy with something else.
        """
        by_time: dict[float, list[bytes]] = {}
        for time, value in events:
            args = [x for k, v in value.items() if v is not None for x in (k, _argument(k, v))]
            by_time.setdefault(time, []).append(osc.message("/dirt/play", args))
        for time, messages in sorted(by_time.items()):
            batch, size = [], 0
            for m in messages:
                if batch and size + len(m) > _MAX_BYTES:
                    self._send(time, batch)
                    batch, size = [], 0
                batch.append(m)
                size += len(m) + 4
            self._send(time, batch)

    def _send(self, time: float, messages: list[bytes]) -> None:
        self._socket.sendto(osc.bundle(time + self.latency, messages), self.address)

    def is_running(self, timeout: float = 1.0) -> bool:
        """Checks whether SuperDirt replies."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            try:
                sock.sendto(osc.message("/dirt/hello"), self.address)
                return sock.recv(1024).startswith(b"/dirt/hello/reply")
            except OSError:
                return False


def _argument(name: str, value: Any) -> str | int | float:
    if isinstance(value, str):
        return value
    return int(value) if name in _INTEGERS else float(value)
