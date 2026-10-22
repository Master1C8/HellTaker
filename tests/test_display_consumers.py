import copy
import unittest
from helltaker_localization import core
from tools.bind_display_consumers import bind, INPUTS


class DisplayConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {key: ((core.PROJECT / path).read_text() if key == 'il' else core.read_json(core.PROJECT / path))
                    for key, path in INPUTS.items()}

    def test_volume_dispatch_and_distinct_initial_fields(self):
        result = bind(self.data)
        self.assertEqual(result['counts']['externalWithRuntimeBinding'], 562)
        self.assertEqual(result['counts']['initialDisplayFields'], 404)
        self.assertEqual(result['counts']['initialProtectedFields'], 331)
        self.assertEqual(len(result['dialogueBlocks']), 439)
        self.assertEqual(len(result['originalMissingSourceReferences']), 22)
        for number in range(15, 19):
            row = result['external'][f'local/m.json:L00{number}']
            volume = [x for x in row['runtimeBindings'] if x['role'] == 'volume-level']
            self.assertEqual(len(volume), 60)
            self.assertEqual({(x['font'], x['serializedFontSize'], x['serializedFontStyle']) for x in volume},
                             {('sharedassets0.assets:359', 30, 0)})
            self.assertTrue(any(x['renderer'] == 'level0:415' for x in row['reviewReferences']))
            self.assertFalse(any(x['renderer'] == 'level0:415' for x in row['runtimeBindings']))
        self.assertIn('local/m.json:L0035', result['protected'])
        self.assertNotIn('local/m.json:L0035', result['external'])
        self.assertTrue(result['protected']['local/m.json:L0035']['runtimeBindings'])
        self.assertEqual(len(result['remainingExternalIds']), 3)

    def test_changed_source_and_missing_field_fail_at_relevant_boundary(self):
        changed = copy.deepcopy(self.data)
        changed['scene']['dialogueElements'][0]['speech'][0]['sourceId'] = 'local/m1.json:L9999'
        with self.assertRaisesRegex(ValueError, 'Source reference changed'):
            bind(changed)
        changed = copy.deepcopy(self.data)
        for row in changed['layouts']['rows']:
            row['consumers'] = [c for c in row.get('consumers', [])
                                if (c['component'], c['field']) != ('level0:414', '.nameText')]
        with self.assertRaisesRegex(ValueError, 'Missing native consumer field'):
            bind(changed)

    def test_credit_method_change_cannot_reuse_dispatch_receipt(self):
        changed = dict(self.data)
        changed['il'] = changed['il'].replace('METHOD Credits::Start\n0000 ldarg.0', 'METHOD Credits::Start\n0000 nop', 1)
        with self.assertRaisesRegex(ValueError, 'Credits method changed'):
            bind(changed)

    def test_style_write_requires_speaker_control_and_nonnull_character(self):
        def block(data):
            return next(row for row in bind(data)['dialogueBlocks']
                        if row['id'] == 'level1:684:dialogueArray[3]')
        positive = block(self.data)
        self.assertEqual(positive['bodyStyleWrite']['fontStyle'], 1)
        self.assertEqual(positive['bodyStyleWrite']['serializedNewChara'], {'fileId': 2, 'pathId': 170})
        self.assertIn('Unresolved', positive['effectiveBodyStyle'])
        changed = copy.deepcopy(self.data)
        component = next(row for row in changed['objects'] if row['id'] == 'level1:684')
        component['fields']['dialogueArray'][3]['newChara'] = {'fileId': 0, 'pathId': 0}
        self.assertIsNone(block(changed)['bodyStyleWrite'])
        changed = copy.deepcopy(self.data)
        node = next(row for row in changed['scene']['dialogueElements']
                    if row['id'] == 'level1:684:dialogueArray[3]')
        node['speakerControlValue'] = 0
        with self.assertRaisesRegex(ValueError, 'speaker control changed'):
            bind(changed)
        component = next(row for row in changed['objects'] if row['id'] == 'level1:684')
        component['fields']['dialogueArray'][3]['name'] = 0
        self.assertIsNone(block(changed)['bodyStyleWrite'])

    def test_style_method_change_requires_review(self):
        changed = dict(self.data)
        changed['il'] = changed['il'].replace('01f1 callvirt Text::set_fontStyle', '01f1 nop', 1)
        with self.assertRaisesRegex(ValueError, 'Dialogue style method changed'):
            bind(changed)


if __name__ == '__main__':
    unittest.main()
