"""Sends /dirt/play to SuperDirt in the same format as Tidal."""

from __future__ import annotations

import socket
import threading
import time
from typing import Any

from ..controls import KINDS
from . import osc

# macOS limits a UDP packet to 9216 bytes.
_MAX_BYTES = 8000


class Bus(int):
    """The number of a control bus that a sound takes a value from."""


class SuperDirt:
    def __init__(self, host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2):
        self.address, self.latency = (host, port), latency
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # The control busses belong to the sound server, which has a port of its own.
        self.server, self._busses, self._asked = (host, 57110), [], float("-inf")

    def send(self, events: list[tuple[float, dict[str, Any]]]) -> None:
        """Sends a list of (time to sound, values)."""
        messages = []
        for at, value in events:
            args = [x for k, v in value.items() if v is not None for x in (k, self._argument(k, v))]
            messages.append((at, osc.message("/dirt/play", args)))
        self._send(messages, self.address)

    def set_busses(self, settings: list[tuple[float, int, Any]]) -> None:
        """Changes control busses. Takes a list of (time, number of the bus, value)."""
        self._send(
            [(at, osc.message("/c_set", [self._bus_index(bus), float(value)])) for at, bus, value in settings],
            self.server,
        )

    def _send(self, messages: list[tuple[float, bytes]], address: tuple[str, int]) -> None:
        """Messages at the same time go into one bundle.

        Sent one by one, the delays would add up while Python is busy with something else.
        """
        by_time: dict[float, list[bytes]] = {}
        for at, m in messages:
            by_time.setdefault(at, []).append(m)
        for at, group in sorted(by_time.items()):
            batch, size = [], 0
            for m in group:
                if batch and size + len(m) > _MAX_BYTES:
                    self._socket.sendto(osc.bundle(at + self.latency, batch), address)
                    batch, size = [], 0
                batch.append(m)
                size += len(m) + 4
            self._socket.sendto(osc.bundle(at + self.latency, batch), address)

    def _argument(self, name: str, value: Any) -> str | int | float:
        if isinstance(value, Bus):
            return f"c{self._bus_index(value)}"
        if isinstance(value, str):
            return value
        return int(value) if KINDS.get(name) == "int" else float(value)

    # ── Questions to SuperDirt ────────────────────────

    def is_running(self, timeout: float = 1.0) -> bool:
        """Checks whether SuperDirt replies."""
        return self._ask("/dirt/hello", timeout) is not None

    def find_busses(self, timeout: float = 1.0) -> None:
        """Asks which busses SuperDirt has set aside, and where its sound server is."""
        reply = self._ask("/dirt/handshake", timeout) or []
        if "&serverPort" in reply:
            self.server = (self.address[0], int(reply[reply.index("&serverPort") + 1]))
        if "&controlBusIndices" in reply:
            self._busses = [int(x) for x in reply[reply.index("&controlBusIndices") + 1 :] if not isinstance(x, str)]

    def _bus_index(self, bus: int) -> int:
        """Until SuperDirt has replied, the number itself is used. That is right if it was started first."""
        if self._busses:
            return self._busses[bus % len(self._busses)]
        if time.monotonic() - self._asked > 5:
            self._asked = time.monotonic()
            threading.Thread(target=self.find_busses, daemon=True).start()
        return int(bus)

    def _ask(self, question: str, timeout: float) -> list[Any] | None:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            try:
                sock.sendto(osc.message(question), self.address)
                address, args = osc.parse(sock.recv(65536))
            except (OSError, ValueError):
                return None
        return args if address == f"{question}/reply" else None
