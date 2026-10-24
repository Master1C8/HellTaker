from io import BytesIO
import unittest
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.font_normalization import normalize_donor
from helltaker_localization.display_compiler import compile_blocks
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow
from helltaker_localization.display_shaping import shape_runs


class DonorNormalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = (core.PROJECT / 'evidence/fitted-long-hi-dialogue-02/original-sharedassets0.assets').read_bytes()
        expected = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
        if core.sha(raw) != expected['sharedassets0.assets']['sha256']:
            raise ValueError('Original font fixture changed')
        asset = next(o.assets_file for o in UnityPy.load(raw).objects)
        cls.body = bytes(asset.objects[358].read_typetree()['m_FontData'])
        cls.donor = bytes(asset.objects[359].read_typetree()['m_FontData'])

    def test_mapping_contextual_forms_and_cap_alignment(self):
        normalized, report = normalize_donor(self.body, self.donor, 'VN Test Body')
        self.assertLess(report['actualScale'], 1)
        self.assertLessEqual(report['capErrorTargetUnits'], 2)
        before, after = TTFont(BytesIO(self.donor)), TTFont(BytesIO(normalized))
        self.assertEqual(before.getBestCmap(), after.getBestCmap())
        text = 'گُه توش. Loremaster، دیو علم'
        a, b = (shape_runs(text, blob, 'fa') for blob in (self.donor, normalized))
        identity = lambda shaped: [(g['glyphId'], g['sourceClusterUtf16'])
                                  for r in shaped['runsInVisualOrder'] for g in r['glyphs']]
        self.assertEqual(identity(a), identity(b))
        same, unchanged = normalize_donor(self.donor, self.donor, 'Unused identity family')
        self.assertEqual(same, self.donor)
        self.assertFalse(unchanged['changed'])

    def test_persian_global_cell_guard_stays_active_with_matching_positive_control(self):
        values = core.read_json(core.PROJECT / 'translations/fa/translation.json')['translations']
        records = [{'id': k, 'text': values[k]['text']}
                   for k in ['local/m1.json:L0002', 'local/m1.json:L0003']]
        blocks = [{'nodeId': 'body', 'records': records},
                  {'nodeId': 'high', 'records': [{'id': 'high', 'text': 'گُه توش.'}]},
                  {'nodeId': 'low', 'records': [{'id': 'low', 'text': '•  Loremaster، دیو علم  •'}]}]
        sizes = {'body': 36, 'high': 36, 'low': 40}
        limits = {'body': 2, 'high': 2, 'low': 1}
        budgets = {'body': [LayoutBudget(960, 120, 60, 36)],
                   'high': [LayoutBudget(960, 120, 60, 36)],
                   'low': [LayoutBudget(2000, 300, 100, 40)]}
        with self.assertRaisesRegex(LayoutOverflow, 'Final shared font metrics exceed consumer height: body'):
            compile_blocks(blocks, self.body, self.donor, 'fa', budgets,
                           native_sizes=sizes, line_limits=limits)
        normalized, _ = normalize_donor(self.body, self.donor, 'VN Test Body')
        _, _, _, report = compile_blocks(blocks, self.body, normalized, 'fa', budgets,
                                         native_sizes=sizes, line_limits=limits)
        self.assertLessEqual(report['finalLineCell'], 60)
        self.assertEqual(len(report['layouts']['body']['lines']), 2)


if __name__ == '__main__':
    unittest.main()
