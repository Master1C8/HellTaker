"""Real serialized scene composition and publication failure boundaries."""
import tempfile
import unittest
from pathlib import Path
from tools import compose_native_bundle as c

ROOT = c.core.PROJECT
GAME = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker')


class CompositionTests(unittest.TestCase):
    def test_overlapping_scene_keeps_both_layers(self):
        original = (GAME/c.DATA/'level21').read_bytes()
        repair = (ROOT/'build/phase1-hint-repair-02/level21').read_bytes()
        ui = (ROOT/'build/initial-text-probe-01/level21').read_bytes()
        ui_ids = c.differences(c.asset(original), c.asset(ui))
        merged, report = c.merge_asset(original, [('repair', repair, {62}), ('ui', ui, ui_ids)])
        result = c.asset(merged)
        self.assertEqual(result.objects[62].read_typetree()['m_IsActive'], 0)
        candidate = c.asset(ui)
        for pid in ui_ids:
            self.assertEqual(result.objects[pid].get_raw_data(), candidate.objects[pid].get_raw_data())
        self.assertEqual(set(report['changedObjects']), ui_ids | {62})
        self.assertTrue(report['allOtherObjectsByteExact'])

    def test_conflicting_object_rejected(self):
        original = (GAME/c.DATA/'level21').read_bytes()
        repair = (ROOT/'build/phase1-hint-repair-02/level21').read_bytes()
        with self.assertRaisesRegex(ValueError, 'Conflicting native layers'):
            c.merge_asset(original, [('a', repair, {62}), ('b', repair, {62})])
        with self.assertRaisesRegex(ValueError, 'unexpected objects'):
            c.merge_asset(original, [('a', repair, {63})])

    def test_failed_publication_removes_only_own_staging(self):
        before = set((ROOT/'build').glob('.helltaker-composed-*'))
        original = (GAME/c.DATA/'level21').read_bytes()
        with tempfile.TemporaryDirectory(dir=ROOT/'build') as parent:
            output = Path(parent)/'bundle'
            with self.assertRaisesRegex(RuntimeError, 'Injected composed-build write failure'):
                c.build(GAME, ROOT/'build/ru-draft-current-01',
                        ROOT/'evidence/cyrillic-font-ru-text-probe',
                        ROOT/'build/phase1-hint-repair-02', ROOT/'build/secret-path-repair-01',
                        output, fail_after_writes=2)
            self.assertFalse(output.exists())
        self.assertEqual(before, set((ROOT/'build').glob('.helltaker-composed-*')))
        self.assertEqual(original, (GAME/c.DATA/'level21').read_bytes())

    def test_delivered_draft(self):
        result = c.verify_bundle(ROOT/'build/ru-composed-draft-01', GAME)
        self.assertEqual(result['files'], 50)
        self.assertEqual(result['kind'], 'draft')
        self.assertFalse(result['textureChanges'])
        self.assertEqual(result['initialFieldsIncluded'], 0)

    def test_synthetic_text_requires_explicit_probe(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'build') as parent:
            with self.assertRaisesRegex(ValueError, 'Synthetic initial text requires'):
                c.build(GAME, ROOT/'build/ru-draft-current-01',
                        ROOT/'evidence/cyrillic-font-ru-text-probe',
                        ROOT/'build/phase1-hint-repair-02', ROOT/'build/secret-path-repair-01',
                        Path(parent)/'bundle', ROOT/'build/initial-text-probe-01',
                        ROOT/'build/initial-text-probe-input.json')

    def test_delivered_probe(self):
        result = c.verify_bundle(ROOT/'build/ru-composed-probe-01', GAME)
        self.assertEqual(result['kind'], 'probe')
        self.assertEqual(result['initialFieldsIncluded'], 404)
        self.assertFalse(result['textureChanges'])


if __name__ == '__main__':
    unittest.main()
