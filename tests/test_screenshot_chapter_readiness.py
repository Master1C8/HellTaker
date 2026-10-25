from pathlib import Path
import unittest
from PIL import Image
from tools.screenshot_chapter_readiness import STANDARD_CHAPTER_STEPS, chapter_readiness

ROOT = Path(__file__).resolve().parents[1]

class ScreenshotChapterReadinessTests(unittest.TestCase):
    def test_complete_expected_standard_chapters(self):
        for step in STANDARD_CHAPTER_STEPS:
            with self.subTest(step=step), Image.open(ROOT / f'evidence/site-screenshots-001/es-419/step-{step:03}.jpg') as image:
                self.assertTrue(chapter_readiness(image, step)['ready'])

    def test_reported_italian_divergence_rejected_as_wrong_scene(self):
        with Image.open(ROOT / 'evidence/screenshot-cli-2026-10-25-006/it/capture/step-004.png') as image:
            result = chapter_readiness(image, 4)
        self.assertFalse(result['ready'])
        self.assertEqual(result['reason'], 'Complete chapter strip not visible')

    def test_complete_wrong_selection_rejected(self):
        with Image.open(ROOT / 'evidence/site-screenshots-001/es-419/step-034.jpg') as image:
            self.assertTrue(chapter_readiness(image, 34)['ready'])
            result = chapter_readiness(image, 4)
        self.assertFalse(result['ready'])
        self.assertEqual(result['reason'], 'Unexpected active chapter')

    def test_other_states_keep_their_own_guard(self):
        self.assertIsNone(chapter_readiness(Image.new('RGB', (1280, 776)), 18))
