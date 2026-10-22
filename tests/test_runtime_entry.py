import unittest
from tools.probe_opening_guard import detect_russian_entry, ROOT


class RuntimeEntryTests(unittest.TestCase):
    def test_both_observed_entries(self):
        for directory, expected in [('composed-runtime-04-phase1','beelzebub-intro'),
                                     ('composed-runtime-05-phase1','opening-prompt')]:
            self.assertEqual(detect_russian_entry(ROOT/'evidence'/directory/'native-window.png'), expected)

    def test_unrelated_gameplay_cannot_authorize_input(self):
        with self.assertRaisesRegex(ValueError,'exactly one reviewed Russian entry state'):
            detect_russian_entry(ROOT/'evidence/original-repair-runtime-07-phase1-fixed/phase1-after-move.png')
