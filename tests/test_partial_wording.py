import copy
import tempfile
from pathlib import Path
import unittest
from helltaker_localization import core
from tools.compile_translation import compile_wording


class PartialWordingTests(unittest.TestCase):
    def setUp(self):
        self.source = core.read_json(core.SOURCE)
        self.wording = core.read_json(core.PROJECT / 'translations/he/wording.json')
        self.wording['files'] = {p: rows for p, rows in self.wording['files'].items()
                                 if p in ('localHM/hm_2.json', 'local/11.json')}
        self.wording['unchangedReasons'] = {key: reason for key, reason in self.wording['unchangedReasons'].items()
                                            if key == 'local/11.json:L0004'}

    def test_partial_compiles_but_cannot_become_complete_pack(self):
        partial = compile_wording(self.source, self.wording, 'he', partial=True)
        self.assertEqual(len(partial['translations']), 35)
        with self.assertRaisesRegex(core.LocalizationError, 'Missing authored wording'):
            compile_wording(self.source, self.wording, 'he')
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'pack'
            with self.assertRaisesRegex(core.LocalizationError, 'cover every visible source ID'):
                core.build_pack(self.source, 'he', output, partial, kind='draft')
            self.assertFalse(output.exists())

    def test_partial_still_rejects_changed_subject_number(self):
        wording = copy.deepcopy(self.wording)
        wording['files']['localHM/hm_2.json']['10'] = 'נבדק 65 מת אתמול. זה נבדק 67.'
        with self.assertRaisesRegex(core.LocalizationError, 'Controls, URLs or numbers changed'):
            compile_wording(self.source, wording, 'he', partial=True)

    def test_proper_name_requires_used_explicit_reason(self):
        wording = copy.deepcopy(self.wording)
        del wording['unchangedReasons']
        with self.assertRaisesRegex(core.LocalizationError, 'Unexplained unchanged wording'):
            compile_wording(self.source, wording, 'he', partial=True)
        wording = copy.deepcopy(self.wording)
        wording['unchangedReasons']['unknown-id'] = 'Cannot waive unrelated text.'
        with self.assertRaisesRegex(core.LocalizationError, 'Unused unchanged wording reason'):
            compile_wording(self.source, wording, 'he', partial=True)


if __name__ == '__main__':
    unittest.main()
