import json
from pathlib import Path
import shutil
import tempfile
import unittest
from helltaker_localization import core
from tools.build_full_text_audit_closure import build


class FullTextAuditClosureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=core.PROJECT / 'build')
        self.root = Path(self.temp.name)
        self.cycle = self.root / 'cycle'
        self.cycle.mkdir()
        for name in ('before-review-rows.json', 'findings.json'):
            shutil.copyfile(core.PROJECT / 'evidence/id/cycle-001' / name, self.cycle / name)

    def tearDown(self): self.temp.cleanup()

    def test_complete_source_and_new_ui_are_included(self):
        result = build(self.cycle, 'id', self.root / 'closure')
        self.assertEqual(969, result['coverage'])
        self.assertEqual(4, result['changed'])
        ids = set(core.read_json(self.root / 'closure/closure-ids.json'))
        initial = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
        self.assertTrue({r['id'] for r in initial['records'] if r['role'] == 'localize-display'} <= ids)
        self.assertIn('local/m1.json:L0005', ids)
        self.assertIn('localHM/hm_m.json:L0002', ids)
        with self.assertRaisesRegex(ValueError, 'output already exists'):
            build(self.cycle, 'id', self.root / 'closure')

    def test_wrong_reviewed_source_is_rejected_even_with_valid_hash(self):
        # Positive control uses the same complete inputs; then change only source
        # fidelity while retaining coverage and a matching reviewed-file digest.
        build(self.cycle, 'id', self.root / 'positive')
        path = self.cycle / 'before-review-rows.json'
        rows = core.read_json(path); rows[0]['source'] += ' changed'
        core.atomic_write(path, core.json_bytes(rows))
        findings = core.read_json(self.cycle / 'findings.json')
        findings['reviewedRowsSha256'] = core.sha(path.read_bytes())
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(findings))
        with self.assertRaisesRegex(ValueError, 'Reviewed source differs'):
            build(self.cycle, 'id', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def test_prior_review_pending_ids_survive_scope_expansion(self):
        cycle = core.PROJECT / 'evidence/es/full-text-cycle-001'
        result = build(cycle, 'es', self.root / 'closure')
        self.assertEqual(969, result['coverage'])
        components = core.read_json(self.root / 'closure/components.json')
        prior = core.read_json(core.PROJECT / 'evidence/es/cycle-001/closure/closure-ids.json')
        self.assertEqual(set(prior), set(components['pendingPriorReview']))
        self.assertTrue(set(prior) <= set(core.read_json(self.root / 'closure/closure-ids.json')))

    def test_changed_prior_wording_cannot_reuse_review(self):
        cycle = core.PROJECT / 'evidence/es/full-text-cycle-001'
        build(cycle, 'es', self.root / 'positive')
        for name in ('before-review-rows.json', 'findings.json'):
            shutil.copyfile(cycle / name, self.cycle / name)
        path = self.cycle / 'before-review-rows.json'
        rows = core.read_json(path)
        snapshot = core.read_json(cycle / 'previous-translation.json')
        row = next(row for row in rows if row['id'] in snapshot['translations'])
        actual = row['target']; row['target'] += ' changed'
        core.atomic_write(path, core.json_bytes(rows))
        findings = core.read_json(self.cycle / 'findings.json')
        findings['reviewedRowsSha256'] = core.sha(path.read_bytes())
        findings['findings'] = [dict(id=row['id'], before=row['target'], after=actual, reason='test')]
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(findings))
        with self.assertRaisesRegex(ValueError, 'Prior reviewed wording differs from baseline'):
            build(self.cycle, 'es', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())


if __name__ == '__main__': unittest.main()
