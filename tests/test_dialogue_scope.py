import copy
import tempfile
import unittest
from pathlib import Path

from helltaker_localization import core
from tools.build_dialogue_scope import derive, load_scope, scope_translation, INPUTS


class DialogueScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.scope = load_scope()
        cls.authored = core.read_json(core.PROJECT / 'translations/ru/translation.json')

    def test_story_choices_remain_distinct_and_menu_choices_are_preserved(self):
        self.assertEqual(self.scope['counts'], {'localized': 516, 'excludedVisible': 49,
                                               'protectedRows': 21, 'initialPlaceholders': 128})
        for key in ('local/11_1.json:L0030', 'local/11_1.json:L0031'):
            self.assertIn(key, self.scope['included'])
            self.assertEqual(self.source['records'][key]['text'], 'Chocolate pancakes.')
        for n in (5, 6, 7):
            self.assertIn(f'local/m1.json:L000{n}', self.scope['excludedVisible'])
        self.assertIn('local/m.json:L0034', self.scope['included'])

    def test_shared_menu_label_cannot_hide_new_dialogue_consumer(self):
        values = [core.read_json(core.PROJECT / p) for p in INPUTS]
        values[1]['external']['local/m1.json:L0005']['runtimeBindings'].append({
            'origin': 'level1:684:dialogueArray[0]', 'role': 'choice-label'})
        with self.assertRaisesRegex(core.LocalizationError, 'Menu choice has another consumer'):
            derive(*values)

    def test_new_initial_dialogue_prose_requires_scope_review(self):
        values = [core.read_json(core.PROJECT / p) for p in INPUTS]
        key = next(iter(self.scope['initialDialoguePlaceholders']))
        row = next(r for r in values[2]['records'] if r['id'] == key)
        row['source'] = 'New dialogue'
        with self.assertRaisesRegex(core.LocalizationError, 'New initial dialogue text'):
            derive(*values)

    def test_built_draft_preserves_every_excluded_and_protected_row(self):
        before = copy.deepcopy(self.authored)
        scoped = scope_translation(self.source, self.scope, self.authored)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'pack'
            core.build_pack(self.source, 'ru', output, scoped, kind='draft')
            for path in self.source['files']:
                actual = core.split_table((output / 'files' / path).read_bytes())
                for number, (text, ending) in enumerate(actual, 1):
                    key = f'{path}:L{number:04d}'
                    record = self.source['records'][key]
                    self.assertEqual(ending, record['ending'])
                    if key not in self.scope['included']:
                        self.assertEqual(text, record['text'], key)
                    else:
                        self.assertEqual(text, self.authored['translations'][key]['text'], key)
        self.assertEqual(self.authored, before)

    def test_missing_or_stale_wording_fails(self):
        key = next(iter(self.scope['included']))
        changed = copy.deepcopy(self.authored)
        del changed['translations'][key]
        with self.assertRaisesRegex(core.LocalizationError, 'Missing dialogue wording'):
            scope_translation(self.source, self.scope, changed)
        changed = copy.deepcopy(self.authored)
        changed['translations'][key]['sourceSha256'] = 'stale'
        with self.assertRaisesRegex(core.LocalizationError, 'Stale authored row'):
            scope_translation(self.source, self.scope, changed)


if __name__ == '__main__':
    unittest.main()
