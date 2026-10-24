import unittest
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_shaping import IcuBidi, shape_arabic_runs, script_runs, SCRIPT_SETS


class DisplayShapingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Static shaping fixtures must not race temporary native preview swaps.
        path = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets')
        data = path.read_bytes()
        expected = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256']
        if core.sha(data) != expected:
            raise ValueError('Original font baseline changed')
        env = UnityPy.load(data)
        asset = next(o.assets_file for o in env.objects)
        cls.font = bytes(asset.objects[359].read_typetree()['m_FontData'])
        cls.face = TTFont(BytesIO(cls.font))

    def test_digits_and_latin_keep_order_inside_rtl_paragraph(self):
        for locale, digits in [('ar', '١٢٣'), ('fa', '۱۲۳')]:
            for text in [digits, 'العربية ' + digits + ' Helltaker 45']:
                shaped = shape_arabic_runs(text, self.font, locale)
                self.assertEqual(shaped['logical'], text)
                for token in [digits] + (['Helltaker', '45'] if 'Helltaker' in text else []):
                    run = next(r for r in shaped['runsInVisualOrder'] if token in r['logical'])
                    self.assertEqual(run['direction'], 'ltr')
                    expected = [self.face.getGlyphID(self.face.getBestCmap()[ord(c)]) for c in token]
                    actual = [g['glyphId'] for g in run['glyphs']]
                    self.assertTrue(any(actual[i:i + len(expected)] == expected for i in range(len(actual))), token)

    def test_joining_control_retained_and_affects_shaping(self):
        joined = shape_arabic_runs('میبینم', self.font, 'fa')
        separated = shape_arabic_runs('می\u200cبینم', self.font, 'fa')
        self.assertIn('\u200c', ''.join(r['logical'] for r in separated['runsInVisualOrder']))
        # Ignore source offsets and the zero-width control glyph: require changed
        # visible joining forms, not merely an extra record in the shaped output.
        visible_ids = lambda result: [g['glyphId'] for r in result['runsInVisualOrder']
                                     for g in r['glyphs'] if g['advance'] != [0, 0]]
        self.assertNotEqual(visible_ids(joined), visible_ids(separated))

    def test_utf16_offsets_do_not_split_supplementary_characters(self):
        text = 'אב 😀 A'
        runs = IcuBidi().runs(text, 'rtl')
        logical = ''.join(r['logical'] for r in sorted(runs, key=lambda r: r['startUtf16']))
        self.assertEqual(logical, text)
        self.assertEqual(max(r['endUtf16'] for r in runs), len(text.encode('utf-16-le')) // 2)

    def test_unsupported_inputs_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Single paragraph'):
            IcuBidi().runs('a\nb', 'rtl')
        with self.assertRaisesRegex(ValueError, 'Only Arabic/Persian'):
            shape_arabic_runs('a', self.font, 'hi')
        with self.assertRaisesRegex(ValueError, 'Unsupported script'):
            shape_arabic_runs('漢', self.font, 'ar')


class JapaneseScriptContractTests(unittest.TestCase):
    def test_mixed_japanese_retains_scripts_punctuation_and_complete_spans(self):
        text = 'VN 漢字・かな カナ!'
        source = dict(logical=text, direction='ltr', startUtf16=0)
        runs = script_runs(source, 'Hani', SCRIPT_SETS['ja'])
        self.assertEqual([r['script'] for r in runs], ['Latn', 'Hani', 'Hira', 'Kana'])
        self.assertEqual(''.join(r['logical'] for r in runs), text)
        self.assertEqual(runs[-1]['endUtf16'], len(text.encode('utf-16-le')) // 2)
        self.assertTrue(all(a['endUtf16'] == b['startUtf16'] for a, b in zip(runs, runs[1:])))

    def test_japanese_exception_does_not_expand_other_locale_script_contracts(self):
        source = dict(logical='かな', direction='ltr', startUtf16=0)
        with self.assertRaisesRegex(ValueError, 'Unsupported script'):
            script_runs(source, 'Hani')
        with self.assertRaisesRegex(ValueError, 'Unsupported script'):
            script_runs(dict(source, logical='Ж'), 'Arab', SCRIPT_SETS['ja'])


if __name__ == '__main__':
    unittest.main()
