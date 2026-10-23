"""Check the complete UI authoring boundary before any native serialization."""
import copy
import unittest
from helltaker_localization import core
from tools.compile_initial_wording import compile_wording


class InitialWordingTests(unittest.TestCase):
    def setUp(self):
        self.manifest = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
        self.wording = core.read_json(core.PROJECT / 'translations/ru/initial-wording.json')

    def compile(self, wording=None):
        return compile_wording(self.manifest, wording or self.wording, 'ru')

    def test_full_coverage_preserves_dormant_fields_and_protected_values(self):
        result = self.compile()
        self.assertEqual(735, len(result['values']))
        high = [r for r in self.manifest['records'] if r['source'] == 'High']
        self.assertEqual(150, len(high))
        self.assertTrue(all(result['values'][r['id']] == 'Громко' for r in high))
        for key, value in self.manifest['preserveExactly'].items():
            self.assertEqual(value, result['values'][key])

    def test_missing_and_extra_wording_rejected(self):
        for kind in ('missing', 'extra'):
            wording = copy.deepcopy(self.wording)
            if kind == 'missing': del wording['wording']['High']
            else: wording['wording']['unknown'] = 'Неизвестно'
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'coverage mismatch'):
                self.compile(wording)

    def test_control_and_leetspeak_values_preserved(self):
        self.compile()
        for source, target, reason in [('•  REST4RT [R or RB]  •', '•  З4НОВО [R или RB]  •', 'Controls, URLs or numbers changed'),
                                       ('•  LIF3 ADVICE [L or LB]  •', '•  ЖИЗНЕННЫЙ СОВЕТ [L or LB]  •', 'Initial numeric/leet glyphs changed')]:
            wording = copy.deepcopy(self.wording)
            wording['wording'][source] = target
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, reason):
                self.compile(wording)

    def test_unknown_locale_and_stale_inputs_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Explicit non-source locale'):
            compile_wording(self.manifest, self.wording, 'xx')
        for field, reason in [('sourceManifestSha256', 'Stale initial wording source'),
                              ('glossarySha256', 'Stale initial wording glossary')]:
            wording = copy.deepcopy(self.wording); wording[field] = '0' * 64
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, reason):
                self.compile(wording)

    def test_reviewed_leet_adaptation_does_not_bypass_control_protection(self):
        source = '•  LIF3 ADVICE [L or LB]  •'
        wording = copy.deepcopy(self.wording)
        target = '•  ЖИЗНЕННЫЙ СОВЕТ [L or LB]  •'
        wording['wording'][source] = target
        wording['leetAdaptations'] = {source: {'status': 'author-reviewed', 'target': target,
            'reason': 'The source digit substitutes a Latin letter, not a gameplay quantity; use a natural localized placeholder.'}}
        self.compile(wording)
        for decision, reason in [({'status': 'draft', 'target': target, 'reason': 'pending'}, 'Unreviewed or stale'),
                                 ({'status': 'author-reviewed', 'target': target + 'x', 'reason': 'reviewed'}, 'Unreviewed or stale')]:
            invalid = copy.deepcopy(wording); invalid['leetAdaptations'][source] = decision
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                self.compile(invalid)
        invalid = copy.deepcopy(wording)
        invalid['wording'][source] = target.replace('[L or LB]', '[L или LB]')
        invalid['leetAdaptations'][source]['target'] = invalid['wording'][source]
        with self.assertRaisesRegex(ValueError, 'Controls, URLs or numbers changed'):
            self.compile(invalid)

    def test_leet_adaptation_cannot_reclassify_another_field(self):
        self.compile()
        wording = copy.deepcopy(self.wording)
        wording['leetAdaptations'] = {'High': {'status': 'author-reviewed', 'target': 'Громко', 'reason': 'unsupported'}}
        with self.assertRaisesRegex(ValueError, 'Only classified initial leet placeholders'):
            self.compile(wording)


if __name__ == '__main__': unittest.main()
