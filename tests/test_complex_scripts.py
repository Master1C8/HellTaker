import unittest
from io import BytesIO
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_shaping import shape_runs
from helltaker_localization.display_layout import layout_block, LayoutBudget


class ComplexScriptTests(unittest.TestCase):
    def shape(self, locale, text):
        name = {'he': 'Hebrew', 'hi': 'Devanagari', 'th': 'Thai'}[locale]
        vendor = core.PROJECT / 'resources/fonts/vendor/noto-complex'
        file = 'NotoSans' + name + 'Latin-Regular.ttf'
        blob = (vendor / file).read_bytes()
        self.assertEqual(core.sha(blob), core.read_json(vendor / 'provenance.json')['outputs'][file]['sha256'])
        font = TTFont(BytesIO(blob))
        return shape_runs(text, blob, locale), font, blob

    def test_hebrew_marks_and_numbers_preserve_bidi_and_source_indices(self):
        text = 'שָׁלוֹם 123 Helltaker'
        shaped, font, blob = self.shape('he', text)
        runs = shaped['runsInVisualOrder']
        self.assertEqual(runs[0]['logical'], 'Helltaker')
        digits = next(run for run in runs if run['logical'] == '123')
        self.assertEqual(digits['direction'], 'ltr')
        self.assertEqual([font.getGlyphOrder()[g['glyphId']] for g in digits['glyphs']], ['one', 'two', 'three'])
        self.assertTrue(any(g['offset'] != [0, 0] for run in runs for g in run['glyphs']))
        self.assertEqual(''.join(run['logical'] for run in sorted(runs, key=lambda r: r['startUtf16'])), text)
        with self.assertRaisesRegex(ValueError, 'Missing donor glyph'):
            shape_runs('א', (core.PROJECT / 'resources/fonts/vendor/noto-serif/NotoSerif-variable.ttf').read_bytes(), 'he')

    def test_hindi_prebase_vowel_conjunct_and_latin_itemization(self):
        shaped, font, _ = self.shape('hi', 'कि क्षि Helltaker श्री')
        runs = shaped['runsInVisualOrder']
        self.assertEqual([r['script'] for r in runs], ['Deva', 'Latn', 'Deva'])
        names = [font.getGlyphOrder()[g['glyphId']] for g in runs[0]['glyphs']]
        self.assertEqual(names[:2], ['ivowelsign03deva', 'kadeva'])
        self.assertIn('kassadeva', names)
        self.assertEqual(runs[0]['glyphs'][0]['sourceClusterUtf16'], runs[0]['glyphs'][1]['sourceClusterUtf16'])
        self.assertEqual(runs[1]['logical'], 'Helltaker ')

    def test_thai_mark_positioning_and_dictionary_wrap_without_lost_text(self):
        shaped, font, blob = self.shape('th', 'น้ำ กิ่ Helltaker')
        self.assertEqual([r['script'] for r in shaped['runsInVisualOrder']], ['Thai', 'Latn'])
        glyphs = shaped['runsInVisualOrder'][0]['glyphs']
        self.assertTrue(any(g['offset'][1] != 0 for g in glyphs))
        self.assertIn('uni0E4D', [font.getGlyphOrder()[g['glyphId']] for g in glyphs])
        text = 'ภาษาไทยภาษาไทยภาษาไทย'
        result = layout_block([{'id': 'thai', 'text': text}], blob, 'th', LayoutBudget(100, 600, 60, 30))
        self.assertGreater(len(result['lines']), 1)
        self.assertEqual(''.join(line['logical'] for line in result['lines']), text)


if __name__ == '__main__':
    unittest.main()
