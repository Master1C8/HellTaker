"""Exercise exact preservation against the complete version-bound native corpus."""
import json
from pathlib import Path
import unittest
from tools.classify_initial_text import validate_preserved

ROOT = Path(__file__).resolve().parents[1]


class InitialTextContractTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / 'resources/initial-text-classification.json').read_text())
        self.target = {r['id']: r['source'] for r in self.manifest['records']}

    def test_all_source_values_are_a_matching_positive_control(self):
        validate_preserved(self.manifest, self.target)

    def test_each_preserved_field_rejects_change_at_equality_boundary(self):
        for key in self.manifest['preserveExactly']:
            with self.subTest(id=key):
                changed = self.target.copy()
                changed[key] += 'changed'
                with self.assertRaisesRegex(ValueError, '^Preserve-exactly mismatch: '):
                    validate_preserved(self.manifest, changed)

    def test_missing_and_unknown_ids_are_not_partial_success(self):
        missing = self.target.copy()
        missing.pop(next(iter(missing)))
        extra = dict(self.target, unknown='x')
        for changed in [missing, extra]:
            with self.assertRaisesRegex(ValueError, 'every initial text ID exactly once'):
                validate_preserved(self.manifest, changed)

    def test_dormant_high_labels_stay_in_display_inventory(self):
        consumers = json.loads((ROOT / 'evidence/initial-text-consumers-01.json').read_text())
        dormant = {r['id'] for r in consumers['renderers']
                   if r['text'] == 'High' and not r['hierarchy'][0]['activeSelf']}
        self.assertEqual(90, len(dormant))
        records = {r['id']: r for r in self.manifest['records']}
        self.assertTrue(all(records[key]['role'] == 'localize-display' for key in dormant))


if __name__ == '__main__':
    unittest.main()
