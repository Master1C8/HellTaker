import unittest
from tools.probe_examtaker_intro_guard import check, REFERENCES, ROOT


class ExamtakerIntroGuardTests(unittest.TestCase):
    def test_reviewed_intro_passes(self):
        for page in REFERENCES:
            result = check(REFERENCES[page][0], page, 123)
            self.assertEqual(result['stateKey'], 'examtaker-intro')
            self.assertEqual(result['pid'], 123)
            with self.assertRaisesRegex(ValueError, 'prompt mismatch'):
                check(REFERENCES[page][0], 1-page, 123)

    def test_other_dialogue_and_chapter_selection_fail(self):
        for path in [ROOT / 'evidence/cyrillic-font-runtime-03-ru-progress/after-advance.png',
                     ROOT / 'evidence/original-repair-runtime-01-examtaker-entry/chapter-title-10.png']:
            with self.assertRaisesRegex(ValueError, 'prompt mismatch'):
                check(path, 0, 123)


if __name__ == '__main__':
    unittest.main()
