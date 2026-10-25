from pathlib import Path
import unittest
from PIL import Image
from tools.screenshot_examtaker_readiness import phase_i_readiness,markers_match
ROOT=Path(__file__).resolve().parents[1]
class ExamtakerReadinessTests(unittest.TestCase):
    def test_actual_swahili_idle_pose_and_reference_are_same_ready_grid_cell(self):
        with Image.open(ROOT/'evidence/screenshot-cli-2026-10-25-011/sw/capture/step-023.png') as actual,Image.open(ROOT/'evidence/site-screenshots-001/es-419/step-023.jpg') as ref:
            self.assertTrue(phase_i_readiness(actual,ref,1.3174285714285714)['ready'])
            self.assertFalse(phase_i_readiness(actual,ref,14)['ready'])
    def test_adjacent_cell_rejected_with_same_valid_marker_population(self):
        ref={'pixels':457,'x':478.05,'y':650.06}
        self.assertTrue(markers_match({'pixels':456,'x':484.53,'y':650.15},ref))
        for dx,dy in [(66.7,0),(0,66.7),(-66.7,0),(0,-66.7)]:
            self.assertFalse(markers_match({'pixels':456,'x':ref['x']+dx,'y':ref['y']+dy},ref))
    def test_missing_player_rejected_and_wrong_viewport_rejected(self):
        self.assertFalse(markers_match({'pixels':0,'x':0,'y':0},{'pixels':457,'x':478,'y':650}))
        with self.assertRaisesRegex(ValueError,'viewport'):
            phase_i_readiness(Image.new('RGB',(10,10)),Image.new('RGB',(10,10)),0)
