"""Runs all of the examples in the documentation, without sound."""

import contextlib
import io
import re
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

import uzupy
from uzupy import Pattern, controls
from uzupy import engine as engine_module
from uzupy.engine import Engine, Slot
from uzupy.live import Session

from .test_link import OfflineLink

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
REFERENCE = (ROOT / "docs" / "reference.md").read_text(encoding="utf-8")
FROM_TIDAL = (ROOT / "docs" / "coming-from-tidal.md").read_text(encoding="utf-8")
LINK = (ROOT / "docs" / "link.md").read_text(encoding="utf-8")
MIDI = (ROOT / "docs" / "midi.md").read_text(encoding="utf-8")
EXTENSION = (ROOT / "src" / "uzupy" / "vscode" / "README.md").read_text(encoding="utf-8")
FIRST = (ROOT / "examples" / "first.py").read_text(encoding="utf-8")
LIVE = (ROOT / "examples" / "ableton_live.py").read_text(encoding="utf-8")


class CheckingEngine(Engine):
    """Looks at the first cycles of everything that is played."""

    def _try(self, pattern):
        super()._try(pattern)
        for hap in pattern.query(Fraction(0), Fraction(8)):
            if needs_a_pitch(hap.value):
                raise ValueError(f"{hap.value['s']} makes no sound without n, note or freq")


def needs_a_pitch(value):
    """Samples have a pitch of their own, but SuperDirt cannot play a synth without one."""
    return value.get("s", "").startswith(("super", "plaits")) and not {"n", "note", "freq"} & set(value)


class SilentOutput:
    def send(self, events):
        pass

    def set_busses(self, settings):
        pass


def blocks(text):
    return [b for b in re.split(r"\n\s*\n", text) if b.strip()]


def from_tables(text):
    """The code in the last column of the tables."""
    for row in re.findall(r"^\| `.*\| (`.*) \|$", text.replace("\\|", "¦"), re.M):
        for code in re.findall(r"`([^`]+)`", row):
            code = code.replace("¦", "|")
            if code.startswith("."):
                code = f"d1 << s('drum*2 sn').n('0 1').note('0 [3,7]'){code}"
            if not code.startswith("how"):
                yield code


class DocsTest(unittest.TestCase):
    def setUp(self):
        engine_module.use(CheckingEngine(SilentOutput(), report=lambda message: None))
        self.addCleanup(engine_module.use, None)
        # superdirt(...) in an example must not connect to a SuperDirt that is running on this computer.
        silent = mock.patch.object(engine_module, "SuperDirt", lambda *args, **kwargs: SilentOutput())
        silent.start()
        self.addCleanup(silent.stop)
        # Nor must enable_link() disturb a Link session on the network.
        for offline in (mock.patch("_link.Link", OfflineLink), mock.patch.object(engine_module, "LINK_WAIT", 0)):
            offline.start()
            self.addCleanup(offline.stop)

    def run_all(self, code):
        session = Session()
        for block in code:
            with self.subTest(block), contextlib.redirect_stdout(io.StringIO()):
                result = session.run(block)
                self.assertTrue(result["ok"], result.get("error"))

    def test_examples(self):
        for text in (README, REFERENCE, FROM_TIDAL, MIDI, LINK, EXTENSION):
            self.run_all(b for example in re.findall(r"```python\n(.*?)```", text, re.S) for b in blocks(example))
        self.run_all(blocks(FIRST))
        self.run_all(blocks(LIVE))

    def test_tables(self):
        self.run_all(code for text in (README, REFERENCE, FROM_TIDAL) for code in from_tables(text))

    def test_the_readme_shows_first_py(self):
        self.assertIn(FIRST.strip(), README)

    def test_everything_is_in_the_reference(self):
        """Add new functions and controls to docs/reference.md, as a heading or in a table of controls."""
        described = set()
        for heading in re.findall(r"^### (.*)$", REFERENCE, re.M):
            described.update(heading.split(", "))
        for row in re.findall(r"^\| (`.*?) \| ", REFERENCE, re.M):
            described.update(re.findall(r"`(\w+)`", row))
        mi = REFERENCE.split("All of the controls:")[1].split("\n## ")[0]
        described.update(re.findall(r"`(\w+)`", mi))
        described.update(f"d{i}" for i in range(1, 17))
        names = {*uzupy.__all__, *(name for name in dir(Pattern) + dir(Slot) if not name.startswith("_")), "engine"}
        names -= {*controls.BUSSES, *controls._SUPERFM, "query"}
        self.assertEqual(sorted(names - described), [])

    def test_the_reference_has_only_real_names(self):
        names = {*uzupy.__all__, *dir(Pattern), *dir(Slot)}
        for heading in re.findall(r"^### ([a-z]\w*(?:, \w+)*)$", REFERENCE, re.M):
            for name in heading.split(", "):
                with self.subTest(name):
                    self.assertIn(name, names)
        for row in re.findall(r"^\| `(\w+)`(?:, `(\w+)`)? \| ", REFERENCE, re.M):
            for name in filter(None, row):
                with self.subTest(name):
                    self.assertIn(name, {*controls.KINDS, *controls.ALIASES, *controls._SEVERAL})

    def test_names_of_scales_and_chords(self):
        listed = REFERENCE.split("### Scales and chords")[1].split("\n## ")[0]
        listed = set(re.findall(r"`([^`]+)`", listed))
        self.assertEqual(listed, {*uzupy.scale_list.split(), *uzupy.chord_list.split()})
        no_bus = re.search(r"needs before the sound starts:\n(.*)\.", REFERENCE)[1]
        self.assertEqual(set(re.findall(r"`(\w+)`", no_bus)), controls._NO_BUS)

    def test_links(self):
        for text in (README, REFERENCE, FROM_TIDAL, MIDI, LINK):
            anchors = [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", text, re.M)]
            for link in re.findall(r"\]\(#([^)]+)\)", text):
                with self.subTest(link):
                    self.assertEqual(anchors.count(link), 1)
        for file, text in (("README.md", README), ("docs/reference.md", REFERENCE), ("docs/x.md", FROM_TIDAL), ("docs/x.md", MIDI), ("docs/x.md", LINK)):
            for link in re.findall(r"\]\((?!#|https?:)([^)#]+)", text):
                with self.subTest(link):
                    self.assertTrue((ROOT / file).parent.joinpath(link).exists())

    def test_names_in_the_readme(self):
        included = README.split("## What is included")[1].split("Not included yet")[0]
        names = Session().names
        for name in set(re.findall(r"`([a-z][a-z_]*[0-9]*)`", included)) - {"uzupy", "c4", "ef5"}:
            with self.subTest(name):
                self.assertTrue(name in names or hasattr(Pattern, name))


if __name__ == "__main__":
    unittest.main()
