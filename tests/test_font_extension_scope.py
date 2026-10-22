import unittest
from pathlib import Path
from io import BytesIO
import UnityPy
from fontTools.ttLib import TTFont
from tools.build_cyrillic_font_patch import extend
from tools.build_alphabet_feasibility_probe import display_values
from helltaker_localization import core


class FontExtensionScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets')
        env=UnityPy.load(p.read_bytes())
        cls.original=bytes(next(o for o in env.objects if o.path_id==358).read_typetree()['m_FontData'])
        cls.donor=(core.PROJECT/'resources/fonts/vendor/noto-serif/NotoSerif-variable.ttf').read_bytes()

    def test_greek_requires_explicit_range_and_retains_mapping(self):
        required={0x03B1,0x20}
        self.assertNotIn(0x03B1,TTFont(BytesIO(self.original)).getBestCmap())
        with self.assertRaisesRegex(ValueError,'outside the declared extension ranges: U\\+03B1'):
            extend(self.original,self.donor,required,'Scope Test')
        payload,report=extend(self.original,self.donor,required,'Scope Test',allowed_ranges=((0x370,0x3FF),),glyph_prefix='vnGreek')
        self.assertEqual(TTFont(BytesIO(payload)).getBestCmap()[0x03B1],'vnGreek03B1')
        self.assertEqual([row['codepoint'] for row in report['added']],[0x03B1])

    def test_greek_range_does_not_enable_other_scripts(self):
        self.assertNotIn(0x0416,TTFont(BytesIO(self.original)).getBestCmap())
        with self.assertRaisesRegex(ValueError,'outside the declared extension ranges: U\\+0416'):
            extend(self.original,self.donor,{0x0416},'Scope Test',allowed_ranges=((0x370,0x3FF),))

    def test_display_normalization_preserves_controls_and_compatibility_characters(self):
        values={'sample':'a\u0306\u0301 [ENTER or A] １２ ﬁ \u200c'}
        self.assertEqual(display_values(values,'none'),values)
        self.assertEqual(display_values(values,'NFC'),{'sample':'ắ [ENTER or A] １２ ﬁ \u200c'})
        self.assertEqual(values['sample'],'a\u0306\u0301 [ENTER or A] １２ ﬁ \u200c')
        with self.assertRaisesRegex(ValueError,'Unknown display normalization'):
            display_values(values,'NFKC')

    def test_static_cff_requires_explicit_conversion_and_keeps_quadratic_glyphs(self):
        donor=(core.PROJECT/'resources/fonts/vendor/noto-cjk/NotoSansCJKjp-Regular.otf').read_bytes()
        args=(self.original,donor,{ord('日'),0x20},'CFF Scope Test')
        options=dict(allowed_ranges=((0x4E00,0x9FFF),),glyph_prefix='vnJP')
        with self.assertRaisesRegex(ValueError,'Static donor requires explicit'):
            extend(*args,**options)
        with self.assertRaisesRegex(ValueError,'CFF donor requires explicit conversion'):
            extend(*args,**options,allow_static_donor=True)
        payload,report=extend(*args,**options,allow_static_donor=True,cubic_error=1.0)
        font=TTFont(BytesIO(payload));glyph=font['glyf'][font.getBestCmap()[ord('日')]]
        self.assertGreater(glyph.numberOfContours,0)
        self.assertFalse(any(flag & 0x80 for flag in glyph.flags))
        self.assertEqual(report['curveConversion']['maxErrorTargetUnits'],1.0)


if __name__=='__main__':
    unittest.main()
