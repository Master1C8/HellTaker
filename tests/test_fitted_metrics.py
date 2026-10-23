"""Real font-builder regressions; no game process or preview mutation."""
import tempfile
import unittest
from pathlib import Path
from helltaker_localization import core
from helltaker_localization.display_layout import LayoutOverflow
from tools.build_shaped_dialogue_probe import build


class FittedMetricsTests(unittest.TestCase):
    def test_thai_floor_rejection_and_explicit_lower_floor(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            rejected = Path(directory) / 'rejected'
            with self.assertRaisesRegex(LayoutOverflow, 'No permitted size fits'):
                build('th', rejected, True, True, True)
            self.assertFalse(rejected.exists())
            output = Path(directory) / 'accepted'
            build('th', output, True, True, True, 24)
            report = core.read_json(output / 'patch.json')
            self.assertEqual(report['effectiveShapingSize'], 24)
            self.assertEqual(report['nativeFontMetricsBefore'], report['nativeFontMetricsAfter'])
            self.assertEqual([r['text'] for r in report['layout']['records']],
                             [s['logical'] for s in report['spans']])
            core.verify_pack(output / 'pack')

    def test_arabic_rounded_cell_contains_unrounded_marks(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            output = Path(directory) / 'candidate'
            build('ar', output, True, True, True)
            report = core.read_json(output / 'patch.json')
            self.assertLessEqual(report['effectiveShapingSize'], 33)
            height = report['nativeLineHeightHypothesis']
            self.assertGreaterEqual(height, max(l['inkHeightPx'] for l in report['layout']['lines']))
            self.assertLessEqual(height * len(report['spans']), 120)

    def test_hebrew_raster_overflow_rejected_before_emission(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            output = Path(directory) / 'candidate'
            build('he', output, True, True, True)
            report = core.read_json(output / 'patch.json')
            self.assertEqual(report['effectiveShapingSize'], 30)
            rejected = next(a for a in report['fitting']['fitting']['attempts'] if a['fontSizePx'] == 31)
            self.assertEqual(rejected['status'], 'rejected')
            self.assertIn('raster advance bound', rejected['reason'])
            reference = core.PROJECT / 'build/fitted-long-he-02'
            self.assertEqual((output / 'sharedassets0.assets').read_bytes(),
                             (reference / 'sharedassets0.assets').read_bytes())


if __name__ == '__main__':
    unittest.main()
