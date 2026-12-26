"""Builds OSC messages. A small implementation with only the types needed here."""

from __future__ import annotations

import struct
from collections.abc import Iterable

_NTP_EPOCH = 2_208_988_800  # seconds from 1900 to 1970


def _string(text: str) -> bytes:
    raw = text.encode() + b"\0"
    return raw + b"\0" * (-len(raw) % 4)


def message(address: str, args: Iterable[str | int | float] = ()) -> bytes:
    tags, data = ",", b""
    for a in args:
        if isinstance(a, str):
            tags, data = tags + "s", data + _string(a)
        elif isinstance(a, int):
            tags, data = tags + "i", data + struct.pack(">i", a)
        else:
            tags, data = tags + "f", data + struct.pack(">f", a)
    return _string(address) + _string(tags) + data


def parse(data: bytes) -> tuple[str, list[str | int | float]]:
    """The opposite of message."""

    def string(i: int) -> tuple[str, int]:
        end = data.index(b"\0", i)
        return data[i:end].decode(), end + 4 - end % 4

    address, i = string(0)
    tags, i = string(i)
    args: list[str | int | float] = []
    for tag in tags[1:]:
        if tag == "s":
            text, i = string(i)
            args.append(text)
        else:
            args.append(struct.unpack_from(f">{tag}", data, i)[0])
            i += struct.calcsize(tag)
    return address, args


def bundle(time: float, messages: Iterable[bytes]) -> bytes:
    """time is a Unix time, like time.time()."""
    seconds = int(time)
    fraction = min(int((time - seconds) * 2**32), 2**32 - 1)
    head = b"#bundle\0" + struct.pack(">II", seconds + _NTP_EPOCH, fraction)
    return head + b"".join(struct.pack(">i", len(m)) + m for m in messages)
