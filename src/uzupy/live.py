"""Receives code from an editor and runs it.

Reads one JSON message per line from standard input and writes one per line to standard output.

    in   {"id": 1, "code": "d1 << s(\\"bd\\")", "line": 3, "file": "song.py"}
    out  {"type": "result", "id": 1, "ok": true}
         {"type": "result", "id": 1, "ok": false, "line": 3, "error": "..."}
         {"type": "log", "text": "..."}
"""

from __future__ import annotations

import ast
import contextlib
import io
import json
import sys
import textwrap
import traceback
from typing import Any, TextIO

import uzupy

from . import engine as engine_module
from . import settings


class _Log(io.TextIOBase):
    """Sends printed text as log messages."""

    def __init__(self, send):
        self._send, self._rest = send, ""

    def writable(self) -> bool:
        return True

    def write(self, text: str) -> int:
        *lines, self._rest = (self._rest + text).split("\n")
        for line in lines:
            self._send({"type": "log", "text": line})
        return len(text)

    def flush(self) -> None:
        if self._rest:
            self._send({"type": "log", "text": self._rest})
            self._rest = ""


class Session:
    """Runs blocks one after another in one namespace. The uzupy names are there from the start."""

    def __init__(self) -> None:
        self.names: dict[str, Any] = {"__name__": "__uzupy__"}
        self.names.update((k, getattr(uzupy, k)) for k in uzupy.__all__)

    def run(self, code: str, line: int = 1, file: str = "<uzupy>") -> dict[str, Any]:
        """Checks the syntax first and runs only valid code. The music keeps going on failure."""
        try:
            tree = ast.parse("\n" * (line - 1) + textwrap.dedent(code), file)
            # As in the REPL, "single" prints the value of a bare expression.
            compiled = compile(ast.Interactive(tree.body), file, "single")
        except SyntaxError as e:
            return {"ok": False, "line": e.lineno or line, "error": f"syntax error: {e.msg}"}
        try:
            exec(compiled, self.names)
        except (Exception, KeyboardInterrupt, SystemExit) as e:
            return {"ok": False, "line": _line_in(e, file) or line, "error": _describe(e)}
        return {"ok": True}


def join_link() -> None:
    """If the settings turn Link on, starts the engine, so that other apps see uzupy even before it plays."""
    try:
        wanted = settings.read().link
    except (OSError, ValueError):
        wanted = True  # the engine says what is wrong
    if wanted:
        engine_module.engine()


def _line_in(error: BaseException, file: str) -> int | None:
    lines = [f.lineno for f in traceback.extract_tb(error.__traceback__) if f.filename == file]
    return lines[-1] if lines else None


def _describe(error: BaseException) -> str:
    if isinstance(error, KeyboardInterrupt):
        return "interrupted"
    if isinstance(error, uzupy.MiniError):
        return str(error)
    return f"{type(error).__name__}: {error}"


def serve(source: TextIO, sink: TextIO) -> None:
    def send(message: dict[str, Any]) -> None:
        sink.write(json.dumps(message, ensure_ascii=False) + "\n")
        sink.flush()

    log = _Log(send)
    session = Session()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        send({"type": "ready", "version": uzupy.__version__})
        join_link()
        for line in source:
            request = json.loads(line)
            result = session.run(request["code"], request.get("line", 1), request.get("file", "<uzupy>"))
            log.flush()
            send({"type": "result", "id": request.get("id"), **result})


def main() -> None:
    # Keep the original streams to ourselves, so that print and input in user code cannot disturb the protocol.
    source = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8")
    sink = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", write_through=True)
    sys.stdin = io.StringIO()
    with contextlib.suppress(KeyboardInterrupt, BrokenPipeError):
        serve(source, sink)
