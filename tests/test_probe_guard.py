import unittest
from PIL import Image
from tools.probe_opening_guard import compare, REFERENCE, PROMPT


class OpeningGuardTests(unittest.TestCase):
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
