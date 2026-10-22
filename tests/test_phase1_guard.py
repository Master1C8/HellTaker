import unittest
from PIL import Image
from tools.probe_phase1_guard import compare_phase1, REFERENCE, ROOT, CROPS


class PhaseOneGuardTests(unittest.TestCase):
    def test_start_and_missing_player(self):
        with Image.open(REFERENCE) as reference:
            compare_phase1(reference, reference)
            altered = reference.convert('RGB')
            altered.paste((0, 0, 0), (440, 632, 503, 705))
            with self.assertRaisesRegex(ValueError, 'starting cell'):
                compare_phase1(altered, reference)

    def test_counter_and_other_scene_rejected(self):
        with Image.open(REFERENCE) as reference:
            altered = reference.convert('RGB')
            altered.paste((0, 0, 0), CROPS['counter'])
            with self.assertRaisesRegex(ValueError, 'prompt mismatch'):
                compare_phase1(altered, reference)
            with Image.open(ROOT / 'evidence/original-repair-runtime-03-secret-fixed/chapter-entered.png') as other:
                with self.assertRaisesRegex(ValueError, 'prompt mismatch'):
                    compare_phase1(other, reference)


if __name__ == '__main__':
    unittest.main()
