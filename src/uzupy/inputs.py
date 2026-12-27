"""Receives values from outside, such as those of the knobs on a MIDI controller.

They come in as OSC messages in the format that Tidal uses, so that the same senders work: /ctrl
with a name and a value. "^name" and ctrl_in(name) read them.
"""

from __future__ import annotations

import socket
import struct
import threading
import time
from collections.abc import Callable

from .core.pattern import pure
from .core.state import missing, states
from .outputs import osc

PORT = 6010  # the same as Tidal
RETRY = 1.0


class ControlInput:
    def __init__(self, report: Callable[[str], None], port: int = PORT):
        self.report, self.port = report, port
        self._closed = False

    def start(self) -> None:
        threading.Thread(target=self._run, name="uzupy controls", daemon=True).start()

    def close(self) -> None:
        self._closed = True
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.sendto(b"", ("127.0.0.1", self.port))  # wakes the thread

    def _run(self) -> None:
        with self._open() as sock:
            self._listen(sock)

    def _listen(self, sock: socket.socket) -> None:
        while not self._closed:
            data = sock.recv(65536)
            try:
                for message in osc.unpack(data):
                    receive(*osc.parse(message))
            except (ValueError, IndexError, struct.error):
                pass  # not OSC, or a kind of value that is of no use here

    def _open(self) -> socket.socket:
        """Waits until the port is free. After a restart, the old process may still have it for a moment.

        This only matters to those who use values from outside, so nobody else hears about it.
        """
        tries, reported = 0, False
        while True:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                sock.bind(("127.0.0.1", self.port))
                return sock
            except OSError:
                sock.close()
            tries += 1
            if tries >= 5 and not reported and (names := sorted(missing)):
                reported = True
                self.report(
                    f"Cannot receive a value for {names[0]}, since port {self.port} is in use. "
                    "Is Tidal or another uzupy running?"
                )
            time.sleep(RETRY)


def receive(address: str, args: list[str | int | float]) -> None:
    if address == "/ctrl" and len(args) == 2:
        name, value = args
        states[str(name)] = pure(value)
