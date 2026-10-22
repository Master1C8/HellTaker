import unittest
from PIL import Image
from tools.probe_opening_guard import compare, REFERENCE, PROMPT, REFERENCES, RUSSIAN_INTRO


class OpeningGuardTests(unittest.TestCase):
    def test_observed_short_native_title_bar_preserves_content_guard(self):
        from pathlib import Path
        path = Path(__file__).resolve().parents[1] / 'evidence/shaped-dialogue-runtime-03-ar/native-window.png'
        with Image.open(path) as actual, Image.open(REFERENCE) as reference:
            self.assertLess(compare(actual, reference), 1.0)
            changed = actual.convert('RGB')
            changed.paste((0, 0, 0), (480, 586, 802, 612))
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(changed, reference)
            with self.assertRaisesRegex(ValueError, 'Unexpected capture scale'):
                compare(actual.resize((1279, 748)), reference)

    def test_uk_probe_requires_letter_sample_and_prompt(self):
        path, _, crop, _ = REFERENCES['uk-probe']
        with Image.open(path) as reference, Image.open(REFERENCES['ru'][0]) as russian:
            self.assertEqual(compare(reference.copy(), reference, crop), 0)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(russian, reference, crop)
            altered = reference.convert('RGB')
            # Keep the shared Latin control line while removing the script sample.
            altered.paste((2, 2, 26), (510, 580, 790, 612))
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(altered, reference, crop)

    def test_intro_guard_accepts_intro_but_rejects_opening(self):
        path, _, crop, _ = RUSSIAN_INTRO
        with Image.open(path) as intro, Image.open(REFERENCES['ru'][0]) as opening:
            self.assertEqual(compare(intro.copy(), intro, crop), 0)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(opening, intro, crop)

    def test_russian_prompt_and_missing_prompt(self):
        path, _, crop, _ = REFERENCES['ru']
        with Image.open(path) as reference:
            self.assertEqual(compare(reference.copy(), reference, crop), 0)
            altered = reference.convert('RGB')
            altered.paste((0, 0, 0), crop)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(altered, reference, crop)

    def test_wrong_locale_reference_rejected(self):
        path, _, crop, _ = REFERENCES['ru']
        with Image.open(path) as russian, Image.open(REFERENCE) as english:
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(english, russian, crop)

    def test_reviewed_prompt_is_accepted(self):
        with Image.open(REFERENCE) as reference:
            self.assertEqual(compare(reference.copy(), reference), 0)

    def test_missing_prompt_rejected_at_matching_dimensions(self):
        with Image.open(REFERENCE) as reference:
            altered = reference.convert('RGB')
            altered.paste((0, 0, 0), PROMPT)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(altered, reference)


if __name__ == '__main__':
    unittest.main()
