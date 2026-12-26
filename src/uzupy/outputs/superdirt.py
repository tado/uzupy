"""SuperDirt に /dirt/play を送る。Tidal と同じ形式。"""

from __future__ import annotations

import socket
from typing import Any

from . import osc

# 整数で送るもの。Tidal と同じ。ほかの数値はすべて小数で送る。
_INTEGERS = {"cut", "channel", "orbit", "octave"}
# macOS の UDP は 1 回に 9216 バイトまで。
_MAX_BYTES = 8000


class SuperDirt:
    def __init__(self, host: str = "127.0.0.1", port: int = 57120, latency: float = 0.2):
        self.address, self.latency = (host, port), latency
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send(self, events: list[tuple[float, dict[str, Any]]]) -> None:
        """(鳴らす時刻, 値) の一覧を送る。

        同じ時刻のものは 1 つの束にまとめる。1 件ずつ送ると、別の計算で Python が
        忙しいときに遅れが積み重なるため。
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
        """SuperDirt が返事をするか確かめる。"""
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
