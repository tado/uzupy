import json
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
