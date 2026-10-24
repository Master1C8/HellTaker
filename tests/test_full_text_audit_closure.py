import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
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

    def test_credit_correction_keeps_complete_scene_blocks(self):
        result = build(core.PROJECT / 'evidence/uk/cycle-001', 'uk', self.root / 'credits')
        self.assertEqual(5, result['changed'])
        context = core.read_json(self.root / 'credits/runtime-context.json')
        self.assertEqual(21, len(context['credits']))
        expected = {row['id']: row for row in core.read_json(
            core.PROJECT / 'evidence/scene-fields-v2/objects.json')}
        ids = set(core.read_json(self.root / 'credits/components.json')['nativeExchange'])
        for key, row in context['credits'].items():
            self.assertEqual(expected[key], row['component'])
            self.assertIn(row['sourceId'], ids)
        for key in ('local/m.json:L0025', 'localHM/hm_m.json:L0005'):
            self.assertIn(key, ids)  # The unchanged contributor follows its changed role.

    def test_credit_component_index_mismatch_rejected(self):
        cycle = core.PROJECT / 'evidence/uk/cycle-001'
        build(cycle, 'uk', self.root / 'positive')
        read_json = core.read_json

        def wrong_credit_index(path):
            value = read_json(path)
            if Path(path).name == 'objects.json':
                next(row for row in value if row['id'] == 'level18:452')['fields']['txtNumber'] += 1
            return value

        with patch.object(core, 'read_json', side_effect=wrong_credit_index):
            with self.assertRaisesRegex(ValueError, 'Credit component binding differs: level18:452'):
                build(cycle, 'uk', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def _menu_correction(self):
        source = core.read_json(core.SOURCE)
        target = core.read_json(core.PROJECT / 'translations/uk/translation.json')['translations']
        initial = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
        native = core.read_json(core.PROJECT / 'translations/uk/initial-translation.json')['values']
        rows = [dict(id=key, source=source['records'][key]['text'], target=row['text'])
                for key, row in target.items()]
        rows += [dict(id=row['id'], source=row['source'], target=native[row['id']])
                 for row in initial['records'] if row['role'] == 'localize-display']
        row = next(row for row in rows if row['id'] == 'local/m.json:L0006')
        after = row['target']; row['target'] = 'Попередня назва музики'
        path = self.cycle / 'before-review-rows.json'
        core.atomic_write(path, core.json_bytes(rows))
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(dict(
            reviewedRowsSha256=core.sha(path.read_bytes()), conceptContextIds=[], findings=[dict(
                id=row['id'], before=row['target'], after=after, reason='Synthetic menu correction')]
        )))

    def test_menu_correction_binds_serialized_field_context(self):
        self._menu_correction()
        result = build(self.cycle, 'uk', self.root / 'menu')
        self.assertEqual(1, result['changed'])
        context = core.read_json(self.root / 'menu/runtime-context.json')
        self.assertEqual(30, len(context['fields']))
        initial = {row['id']: row for row in core.read_json(
            core.PROJECT / 'resources/initial-text-classification.json')['records']}
        for key, row in context['fields'].items():
            self.assertEqual(initial[key], row)

    def test_unknown_consumer_still_rejected_after_valid_menu_control(self):
        self._menu_correction()
        build(self.cycle, 'uk', self.root / 'positive')
        read_json = core.read_json

        def unknown_origin(path):
            value = read_json(path)
            if Path(path).name == 'display-consumer-bindings-04.json':
                value['external']['local/m.json:L0006']['runtimeBindings'][0]['origin'] = 'unknown:consumer'
            return value

        # Only consumer inventory is replaced; real source/targets and earlier
        # guards stay valid. This does not test extraction or runtime dispatch.
        with patch.object(core, 'read_json', side_effect=unknown_origin):
            with self.assertRaisesRegex(ValueError, 'Unclassified consumer topology: unknown:consumer'):
                build(self.cycle, 'uk', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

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

    def test_legacy_review_proves_complete_delta_and_keeps_pending_ids(self):
        cycle = core.PROJECT / 'evidence/he/full-text-cycle-001'
        result = build(cycle, 'he', self.root / 'closure')
        self.assertEqual(969, result['coverage'])
        self.assertEqual(809, result['closure'])
        prior = core.read_json(core.PROJECT / 'evidence/he/cycle-001/closure-v2/closure-ids.json')
        components = core.read_json(self.root / 'closure/components.json')
        self.assertEqual(356, len(prior))
        self.assertEqual(set(prior), set(components['pendingPriorReview']))

    def _legacy_review_copy(self):
        cycle = core.PROJECT / 'evidence/he/full-text-cycle-001'
        build(cycle, 'he', self.root / 'positive')
        for name in ('before-review-rows.json', 'findings.json'):
            shutil.copyfile(cycle / name, self.cycle / name)
        findings = core.read_json(self.cycle / 'findings.json')
        binding = findings['priorReviewBindings'][0]
        review = core.read_json(core.PROJECT / binding['semanticReview'])
        return findings, binding, review

    def _write_legacy_review(self, findings, binding, review):
        path = self.root / 'semantic-review.json'
        core.atomic_write(path, core.json_bytes(review))
        binding['semanticReview'] = str(path.relative_to(core.PROJECT))
        binding['semanticReviewSha256'] = core.sha(path.read_bytes())
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(findings))

    def test_legacy_final_artifact_mismatch_rejected_after_resealing_report(self):
        findings, binding, review = self._legacy_review_copy()
        review['finalInputs']['translations/he/translation.json'] = '0' * 64
        self._write_legacy_review(findings, binding, review)
        with self.assertRaisesRegex(ValueError, 'Prior reviewed artifact mismatch'):
            build(self.cycle, 'he', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def test_legacy_incomplete_delta_rejected_after_resealing_report(self):
        findings, binding, review = self._legacy_review_copy()
        review['correctedCount'] -= 1
        self._write_legacy_review(findings, binding, review)
        with self.assertRaisesRegex(ValueError, 'Legacy correction coverage differs'):
            build(self.cycle, 'he', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def test_resource_fit_chain_preserves_both_pending_closures(self):
        for locale in ('fr', 'de'):
            with self.subTest(locale=locale):
                cycle = core.PROJECT / f'evidence/{locale}/full-text-cycle-001'
                result = build(cycle, locale, self.root / locale)
                self.assertEqual(969, result['coverage'])
                pending = set()
                for number in ('001', '002'):
                    pending.update(core.read_json(core.PROJECT /
                        f'evidence/{locale}/cycle-{number}/closure/closure-ids.json'))
                components = core.read_json(self.root / locale / 'components.json')
                self.assertEqual(pending, set(components['pendingPriorReview']))

    def _delta_cycle_copy(self):
        cycle = core.PROJECT / 'evidence/fr/full-text-cycle-001'
        build(cycle, 'fr', self.root / 'positive')
        for name in ('before-review-rows.json', 'findings.json'):
            shutil.copyfile(cycle / name, self.cycle / name)
        return core.read_json(self.cycle / 'findings.json')

    def test_omitting_resource_fit_delta_cannot_bless_current_target(self):
        findings = self._delta_cycle_copy()
        findings['priorReviewBindings'][0]['reviewDeltas'] = []
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(findings))
        with self.assertRaisesRegex(ValueError, 'Review delta chain does not reach archived target'):
            build(self.cycle, 'fr', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def _reseal_delta_report(self, findings, field, value):
        delta = findings['priorReviewBindings'][0]['reviewDeltas'][0]
        report = core.read_json(core.PROJECT / delta['semanticReview'])
        report[field] = value
        path = self.root / 'semantic-delta.json'
        core.atomic_write(path, core.json_bytes(report))
        delta['semanticReview'] = str(path.relative_to(core.PROJECT))
        delta['semanticReviewSha256'] = core.sha(path.read_bytes())
        core.atomic_write(self.cycle / 'findings.json', core.json_bytes(findings))

    def test_resealed_delta_report_must_cover_actual_correction(self):
        findings = self._delta_cycle_copy()
        self._reseal_delta_report(findings, 'changedSourceIds', [])
        with self.assertRaisesRegex(ValueError, 'Review delta correction coverage differs'):
            build(self.cycle, 'fr', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())

    def test_resealed_delta_report_must_name_actual_predecessor(self):
        findings = self._delta_cycle_copy()
        self._reseal_delta_report(findings, 'priorAudit', 'unrelated-review.json')
        with self.assertRaisesRegex(ValueError, 'Review delta predecessor differs'):
            build(self.cycle, 'fr', self.root / 'negative')
        self.assertFalse((self.root / 'negative').exists())


if __name__ == '__main__': unittest.main()
