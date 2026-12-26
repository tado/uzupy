"""Mistakes in chords, and arp in real time. The notes are checked in test_golden.py."""

import unittest
from fractions import Fraction

from uzupy import MiniError, arp, mini, n, note, s
from uzupy.chords import ARPS
from uzupy.mini import as_note


class ChordTest(unittest.TestCase):
    def test_mistakes_show_the_position(self):
        for text, message, column in (
            ("c'maj e'mni", "no chord called mni. Did you mean min", 8),
            ("c'maj'x", "expected a chord modifier such as i, o, d1 or 5: x", 6),
            ("c'maj'io", "expected a chord modifier", 6),
            ("c'maj'", "unexpected end", 6),
            ("h'maj", "expected a number or a note name: h", 0),
        ):
            with self.subTest(text), self.assertRaisesRegex(MiniError, message) as caught:
                note(text)
            self.assertEqual(caught.exception.column, column)

    def test_quotes_still_work_in_sample_names(self):
        self.assertEqual([h.value for h in s("it's")(0, 1)], [{"s": "it's"}])


class ArpTest(unittest.TestCase):
    def onsets(self, pattern, end, step):
        found = []
        for i in range(int(end / step)):
            found += [(h.whole, h.value) for h in pattern(i * step, (i + 1) * step) if h.has_onset()]
        return sorted(found)

    def test_same_result_however_it_is_queried(self):
        """The engine asks for short spans. Chords that cross them must not be cut up."""
        for text in ("[c'maj]/2", "[c'maj]*1.5", "c'min7@3 e", "[c,<e g>*2]", "c'<maj min7>*3"):
            for mode in ("up", "disconverge"):
                pattern = mini(text, as_note).arp(mode)
                with self.subTest(text, mode=mode):
                    whole = self.onsets(pattern, 6, Fraction(6))
                    self.assertTrue(whole)
                    self.assertEqual(self.onsets(pattern, 6, Fraction(1, 32)), whole)

    def test_long_chord(self):
        found = self.onsets(mini("[c'maj]/2", as_note).arp("up"), 2, Fraction(1, 7))
        self.assertEqual([(w[0], v) for w, v in found], [(0, 0), (Fraction(2, 3), 4), (Fraction(4, 3), 7)])

    def test_single_notes_never_fail(self):
        """The real Tidal crashes on some of these."""
        for mode in ARPS:
            self.assertLessEqual(len(mini("c", as_note).arp(mode)(0, 1)), 2, mode)

    def test_as_transform_and_mistakes(self):
        chord = n("c'maj").s("superpiano")
        self.assertEqual(repr(arp("up&down")(chord)), repr(chord.arp("<up&down>")))
        with self.assertRaisesRegex(ValueError, "no arp mode called updwn. Did you mean"):
            chord.arp("updwn")(0, 1)


if __name__ == "__main__":
    unittest.main()
