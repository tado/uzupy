"""Runs all of the examples in the documentation, without sound."""

import contextlib
import io
import re
import unittest
from pathlib import Path

from uzupy import Pattern
from uzupy import engine as engine_module
from uzupy.engine import Engine
from uzupy.live import Session

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
REFERENCE = (ROOT / "docs" / "reference.md").read_text(encoding="utf-8")
FIRST = (ROOT / "examples" / "first.py").read_text(encoding="utf-8")


class SilentOutput:
    def send(self, events):
        pass

    def set_busses(self, settings):
        pass


def blocks(text):
    return [b for b in re.split(r"\n\s*\n", text) if b.strip()]


def from_tables(text):
    """The right column of the tables that compare Tidal and uzupy."""
    for row in re.findall(r"^\| `.*\| (`.*) \|$", text, re.M):
        for code in re.findall(r"`([^`]+)`", row):
            if code.startswith("."):
                code = f"d1 << s('drum*2 sn').n('0 1').note('0 [3,7]'){code}"
            if not code.startswith("how"):
                yield code


class DocsTest(unittest.TestCase):
    def setUp(self):
        engine_module.use(Engine(SilentOutput()))
        self.addCleanup(engine_module.use, None)

    def run_all(self, code):
        session = Session()
        for block in code:
            with self.subTest(block), contextlib.redirect_stdout(io.StringIO()):
                result = session.run(block)
                self.assertTrue(result["ok"], result.get("error"))

    def test_examples(self):
        for text in (README, REFERENCE):
            self.run_all(b for example in re.findall(r"```python\n(.*?)```", text, re.S) for b in blocks(example))
        self.run_all(blocks(FIRST))

    def test_tables(self):
        self.run_all([*from_tables(README), *from_tables(REFERENCE)])

    def test_the_readme_shows_first_py(self):
        self.assertIn(FIRST.strip(), README)

    def test_names_in_the_readme(self):
        included = README.split("## What is included")[1].split("Not included yet")[0]
        names = Session().names
        for name in set(re.findall(r"`([a-z][a-z_]*[0-9]*)`", included)) - {"uzupy", "c4", "ef5"}:
            with self.subTest(name):
                self.assertTrue(name in names or hasattr(Pattern, name))


if __name__ == "__main__":
    unittest.main()
