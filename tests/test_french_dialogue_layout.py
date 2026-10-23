import unittest
from pathlib import Path
import UnityPy
from helltaker_localization import core
from helltaker_localization.display_shaping import shape_runs
from helltaker_localization.display_layout import LayoutBudget, fit_block


class FrenchDialogueLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets')
        raw=path.read_bytes()
        if core.sha(raw)!=core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256']:
            raise ValueError('Original font baseline changed')
        asset=next(o.assets_file for o in UnityPy.load(raw).objects)
        cls.font=bytes(asset.objects[358].read_typetree()['m_FontData'])

    def test_french_accents_ligature_and_controls_keep_logical_spans(self):
        text='« Œuvre, café et crêpes ? » Appuyez sur [ENTER or A].'
        shaped=shape_runs(text,self.font,'fr')
        self.assertEqual(shaped['baseDirection'],'ltr')
        self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
        self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
        result=fit_block([{'id':'quote','text':text}],self.font,'fr',
                         [LayoutBudget(960,120,60,36)],max_lines=2)
        self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
        self.assertEqual(result['lines'][0]['startUtf16'],0)
        self.assertEqual(result['lines'][-1]['endUtf16'],len(text.encode('utf-16-le'))//2)

    def test_french_configuration_does_not_accept_a_cyrillic_fallback(self):
        shape_runs('Salut',self.font,'fr')
        with self.assertRaisesRegex(ValueError,'Unsupported script'):
            shape_runs('Привет',self.font,'fr')
        with self.assertRaisesRegex(ValueError,'Unsupported shaping locale'):
            shape_runs('Salut',self.font,'unknown')

    def test_spanish_inverted_punctuation_and_accents_keep_spans(self):
        for locale in ('es', 'es-419'):
            with self.subTest(locale=locale):
                text='¿Dónde está el ángel? ¡Aquí! Pulse [ENTER or A].'
                shaped=shape_runs(text,self.font,locale)
                self.assertEqual(shaped['baseDirection'],'ltr')
                self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
                self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
                result=fit_block([{'id':'spanish','text':text}],self.font,locale,
                                 [LayoutBudget(960,120,60,36)],max_lines=2)
                self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
                self.assertEqual(result['lines'][-1]['endUtf16'],len(text.encode('utf-16-le'))//2)
                with self.assertRaisesRegex(ValueError,'Unsupported script'):
                    shape_runs('Привет',self.font,locale)

    def test_german_umlauts_sharp_s_and_quotes_keep_spans(self):
        text='„Grüße aus der Hölle“, sagt Ihr. ÄÖÜ äöü ß.'
        shaped=shape_runs(text,self.font,'de')
        self.assertEqual(shaped['baseDirection'],'ltr')
        self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
        self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
        result=fit_block([{'id':'german','text':text}],self.font,'de',
                         [LayoutBudget(960,120,60,36)],max_lines=2)
        self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
        with self.assertRaisesRegex(ValueError,'Unsupported script'):
            shape_runs('Привет',self.font,'de')

    def test_italian_accents_elisions_and_controls_keep_spans(self):
        text='«Crêpe e caffè all’Inferno?» È già qui. Premi [ENTER or A].'
        shaped=shape_runs(text,self.font,'it')
        self.assertEqual(shaped['baseDirection'],'ltr')
        self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
        self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
        result=fit_block([{'id':'italian','text':text}],self.font,'it',
                         [LayoutBudget(960,120,60,36)],max_lines=2)
        self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
        self.assertEqual(result['lines'][-1]['endUtf16'],len(text.encode('utf-16-le'))//2)
        with self.assertRaisesRegex(ValueError,'Unsupported script'):
            shape_runs('Привет',self.font,'it')

    def test_brazilian_portuguese_nasal_vowels_cedilla_and_controls(self):
        text='A bênção da criação: maçã, demônias, café. [ENTER or A]'
        shaped=shape_runs(text,self.font,'pt-BR')
        self.assertEqual(shaped['baseDirection'],'ltr')
        self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
        self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
        result=fit_block([{'id':'portuguese','text':text}],self.font,'pt-BR',
                         [LayoutBudget(960,120,60,36)],max_lines=2)
        self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
        self.assertEqual(result['lines'][-1]['endUtf16'],len(text.encode('utf-16-le'))//2)
        with self.assertRaisesRegex(ValueError,'Unsupported script'):
            shape_runs('Привет',self.font,'pt-BR')

    def test_dutch_diaeresis_accents_and_controls(self):
        text='Eén naïeve engel, knieën en hiërarchie. Druk op [ENTER or A].'
        shaped=shape_runs(text,self.font,'nl')
        self.assertEqual(shaped['baseDirection'],'ltr')
        self.assertEqual(''.join(r['logical'] for r in shaped['runsInVisualOrder']),text)
        self.assertTrue(all(g['glyphId']>0 for r in shaped['runsInVisualOrder'] for g in r['glyphs']))
        result=fit_block([{'id':'dutch','text':text}],self.font,'nl',
                         [LayoutBudget(960,120,60,36)],max_lines=2)
        self.assertEqual(''.join(r['logical'] for r in result['lines']),text)
        self.assertEqual(result['lines'][-1]['endUtf16'],len(text.encode('utf-16-le'))//2)
        with self.assertRaisesRegex(ValueError,'Unsupported script'):
            shape_runs('Привет',self.font,'nl')
