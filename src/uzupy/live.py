"""エディターからコードを受け取って実行する。

標準入力から 1 行に 1 つ JSON を受け取り、標準出力に 1 行に 1 つ JSON を返す。

    受信 {"id": 1, "code": "d1 << s(\\"bd\\")", "line": 3, "file": "song.py"}
    送信 {"type": "result", "id": 1, "ok": true}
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


class _Log(io.TextIOBase):
    """print の出力を log メッセージにして送る。"""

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
    """1 つの名前空間でブロックを順に実行する。uzupy の名前は最初から使える。"""

    def __init__(self) -> None:
        self.names: dict[str, Any] = {"__name__": "__uzupy__"}
        self.names.update((k, getattr(uzupy, k)) for k in uzupy.__all__)

    def run(self, code: str, line: int = 1, file: str = "<uzupy>") -> dict[str, Any]:
        """まず構文を確かめ、正しいときだけ実行する。失敗しても演奏は止まらない。"""
        try:
            tree = ast.parse("\n" * (line - 1) + textwrap.dedent(code), file)
            # "single" は REPL と同じで、最後に残った値を表示する。
            compiled = compile(ast.Interactive(tree.body), file, "single")
        except SyntaxError as e:
            return {"ok": False, "line": e.lineno or line, "error": f"構文エラー: {e.msg}"}
        try:
            exec(compiled, self.names)
        except (Exception, KeyboardInterrupt, SystemExit) as e:
            return {"ok": False, "line": _line_in(e, file) or line, "error": _describe(e)}
        return {"ok": True}


def _line_in(error: BaseException, file: str) -> int | None:
    lines = [f.lineno for f in traceback.extract_tb(error.__traceback__) if f.filename == file]
    return lines[-1] if lines else None


def _describe(error: BaseException) -> str:
    if isinstance(error, KeyboardInterrupt):
        return "中断しました"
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
        for line in source:
            request = json.loads(line)
            result = session.run(request["code"], request.get("line", 1), request.get("file", "<uzupy>"))
            log.flush()
            send({"type": "result", "id": request.get("id"), **result})


def main() -> None:
    # 実行したコードの print や入力待ちが通信と混ざらないように、元の入出力を確保しておく。
    source = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8")
    sink = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", write_through=True)
    sys.stdin = io.StringIO()
    with contextlib.suppress(KeyboardInterrupt, BrokenPipeError):
        serve(source, sink)
