import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import uzupy
from uzupy import editor

ROOT = Path(__file__).parent.parent


class EditorTest(unittest.TestCase):
    def test_versions_and_repository_match(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        extension = json.loads((editor.SOURCE / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(project["version"], uzupy.__version__)
        self.assertEqual(project["version"], extension["version"])
        self.assertEqual(project["urls"]["Repository"], extension["repository"]["url"])

    def test_package_has_every_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with zipfile.ZipFile(editor.build_vsix(Path(directory))) as z:
                packed = {n.removeprefix("extension/") for n in z.namelist() if n.startswith("extension/")}
        self.assertEqual(packed, {p.name for p in editor.SOURCE.iterdir()})

    def test_runs_the_code_command(self):
        """本物と同じ並びの code コマンドを置いて、渡される引数を確かめる。"""
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "Microsoft VS Code" / "bin"
            folder.mkdir(parents=True)
            log = folder / "args.txt"
            (folder / "code").write_text(f'#!/bin/sh\necho "$@" > "{log}"\n', encoding="utf-8", newline="\n")
            (folder / "code").chmod(0o755)
            if os.name == "nt":  # Windows では拡張子のない code は sh 用で、code.cmd が本体
                (folder / "code.cmd").write_text(f'@echo %* > "{log}"\n', encoding="utf-8")
            path = os.pathsep.join([str(folder), os.environ["PATH"]])
            with mock.patch.dict(os.environ, PATH=path), mock.patch("builtins.print"):
                editor.install_vscode()
            args = log.read_text(encoding="utf-8")
        self.assertIn("--install-extension", args)
        self.assertIn(f"uzupy-{uzupy.__version__}.vsix", args)


class CommandTest(unittest.TestCase):
    def test_help_without_japanese_encoding(self):
        """英語版 Windows でパイプにつないだときなど、日本語を書けない出力でも落ちない。"""
        done = subprocess.run(
            [sys.executable, "-m", "uzupy", "--help"],
            capture_output=True,
            env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        )
        self.assertEqual(done.returncode, 0, done.stderr.decode(errors="replace"))
        self.assertIn(b"vscode", done.stdout)


if __name__ == "__main__":
    unittest.main()
