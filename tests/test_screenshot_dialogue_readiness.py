from pathlib import Path
import unittest
from PIL import Image

from tools.screenshot_dialogue_readiness import (
    ReadinessLatch, advance_ready, dialogue_readiness, identity_crops,
)

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'evidence/screenshot-cli-2026-10-25-001'


class ScreenshotDialogueReadinessTests(unittest.TestCase):
    def inspect(self, path):
        with Image.open(path) as image:
            return dialogue_readiness(image)

    def test_same_german_opening_rejects_artwork_before_text_then_accepts_ready_prompt(self):
        early = self.inspect(RUN / 'de/capture/step-000.png')
        ready = self.inspect(RUN / 'de/capture/step-001.png')
        self.assertFalse(early['ready'])
        self.assertEqual(early['promptPixels'], 0)
        self.assertEqual(early['visibleBodyPixels'], 0)
        self.assertTrue(ready['ready'])

    def test_other_locales_dialogue_pass_and_selected_menu_does_not(self):
        gallery = ROOT / 'dist/site-screenshots-cli-2026-10-25-001'
        self.assertTrue(self.inspect(gallery / 'zh-01-beelzebub-dialogue.png')['ready'])
        self.assertTrue(self.inspect(gallery / 'ja-12-home-justice-conversation.png')['ready'])
        self.assertFalse(self.inspect(gallery / 'zh-02-main-menu.png')['ready'])

    def test_wrong_viewport_rejected_before_marker_checks(self):
        with self.assertRaisesRegex(ValueError, 'native 1280x776 viewport'):
            dialogue_readiness(Image.new('RGB', (964, 1200)))

    def test_transient_ready_prompt_does_not_pass_engine_input_enable_boundary(self):
        latch = ReadinessLatch()
        self.assertFalse(latch.observe(True, 10))
        self.assertFalse(latch.observe(True, 10.2))
        self.assertFalse(latch.observe(False, 10.3))
        self.assertFalse(latch.observe(True, 10.4))
        self.assertTrue(latch.observe(True, 10.8))

    def test_animated_prompt_phase_does_not_reset_continuous_scene_readiness(self):
        latch = ReadinessLatch()
        cue = {'ready': True}
        self.assertFalse(advance_ready(30, 0, cue, latch, 10))
        self.assertFalse(advance_ready(25, 0, cue, latch, 10.2))
        self.assertTrue(advance_ready(9, 0, cue, latch, 10.4))
        self.assertEqual(identity_crops([[200,200,600,250],[625,674,30,18]]), [[200,200,600,250]])

    def test_wrong_scene_resets_readiness_even_with_visible_prompt(self):
        latch = ReadinessLatch()
        cue = {'ready': True}
        self.assertFalse(advance_ready(9, 0, cue, latch, 10))
        self.assertFalse(advance_ready(30, 30, cue, latch, 10.3))
        self.assertFalse(advance_ready(9, 0, cue, latch, 10.4))
        with self.assertRaisesRegex(ValueError,'non-prompt scene identity'):
            identity_crops([[625,674,30,18]])
