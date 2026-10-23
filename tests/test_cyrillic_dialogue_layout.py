import unittest
from helltaker_localization import core
from helltaker_localization.display_shaping import shape_runs
from helltaker_localization.display_layout import LayoutBudget, fit_block


class CyrillicDialogueLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.font = (core.PROJECT / 'resources/fonts/vendor/noto-serif/NotoSerif-variable.ttf').read_bytes()

    def test_cyrillic_latin_and_numbers_keep_order_and_complete_spans(self):
        text = 'Подопытный 67 — нажми [ENTER or A].'
        shaped = shape_runs(text, self.font, 'ru')
        runs = shaped['runsInVisualOrder']
        self.assertEqual(''.join(r['logical'] for r in runs), text)
        self.assertEqual({r['script'] for r in runs}, {'Cyrl', 'Latn'})
        self.assertTrue(all(r['direction'] == 'ltr' for r in runs))
        self.assertTrue(all(g['glyphId'] != 0 for r in runs for g in r['glyphs']))
        layout = fit_block([{'id': 'test', 'text': text}], self.font, 'ru',
                           [LayoutBudget(400, 120, 60, 36), LayoutBudget(400, 120, 60, 30)],
                           max_lines=2)
        self.assertEqual(''.join(line['logical'] for line in layout['lines']), text)
        self.assertLessEqual(len(layout['lines']), 2)

    def test_unsupported_script_does_not_silently_use_russian_font(self):
        with self.assertRaisesRegex(ValueError, 'Unsupported script'):
            shape_runs('Подопытный א', self.font, 'ru')


if __name__ == '__main__':
    unittest.main()
