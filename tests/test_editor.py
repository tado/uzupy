import json
import os
import re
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

    def test_license(self):
        """The extension carries a copy, since only its own folder is published."""
        copy = (editor.SOURCE / "LICENSE.txt").read_text(encoding="utf-8")
        self.assertEqual(copy, (ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_links_work_on_the_marketplace(self):
        """There, links cannot be relative, and pictures need https and must not be SVG."""
        here = "https://github.com/tado/uzupy/blob/main/"
        for name in ("README.md", "CHANGELOG.md"):
            text = (editor.SOURCE / name).read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                with self.subTest(link):
                    self.assertTrue(link.startswith("https://"))
                    if link.startswith(here):
                        self.assertTrue((ROOT / link.removeprefix(here)).exists())
            for picture in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
                with self.subTest(picture):
                    self.assertFalse(picture.endswith(".svg"))

    def test_the_readme_lists_every_command_and_setting(self):
        contributes = json.loads((editor.SOURCE / "package.json").read_text(encoding="utf-8"))["contributes"]
        text = (editor.SOURCE / "README.md").read_text(encoding="utf-8")
        for command in contributes["commands"]:
            self.assertIn(f"| {command['category']}: {command['title']} |", text)
        for setting in contributes["configuration"]["properties"]:
            self.assertIn(f"`{setting}`", text)

    def test_icon(self):
        """VS Code needs a square PNG of at least 128 pixels."""
        extension = json.loads((editor.SOURCE / "package.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            with zipfile.ZipFile(editor.build_vsix(Path(directory))) as z:
                data = z.read(f"extension/{extension['icon']}")
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        self.assertEqual(width, height)
        self.assertGreaterEqual(width, 128)

    def test_runs_the_code_command(self):
        """Puts a code command in place, laid out like the real one, and checks its arguments."""
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "Microsoft VS Code" / "bin"
            folder.mkdir(parents=True)
            log = folder / "args.txt"
            (folder / "code").write_text(f'#!/bin/sh\necho "$@" > "{log}"\n', encoding="utf-8", newline="\n")
            (folder / "code").chmod(0o755)
            if os.name == "nt":  # on Windows, code without an extension is for sh and code.cmd is the real one
                (folder / "code.cmd").write_text(f'@echo %* > "{log}"\n', encoding="utf-8")
            path = os.pathsep.join([str(folder), os.environ["PATH"]])
            with mock.patch.dict(os.environ, PATH=path), mock.patch("builtins.print"):
                editor.install_vscode()
            args = log.read_text(encoding="utf-8")
        self.assertIn("--install-extension", args)
        self.assertIn(f"uzupy-{uzupy.__version__}.vsix", args)


if __name__ == "__main__":
    unittest.main()
