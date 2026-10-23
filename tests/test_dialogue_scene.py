import copy
import unittest
import tempfile
import shutil
from pathlib import Path
import UnityPy
from helltaker_localization import core
from helltaker_localization.dialogue_scene import patch_speech
from tools.extract_scene_fields import Decoder


class DialogueSceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decoder = Decoder(core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/game-fields.json'))
        cls.scene = (core.PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data/level1').read_bytes()
        manifest = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
        assert core.sha(cls.scene) == manifest['level1']['sha256']
        cls.raw = next(o for o in UnityPy.load(cls.scene).objects if o.path_id == 684).get_raw_data()
        cls.remap = {'nodeIndex': 3, 'expectedIndices': [6], 'compiledIndices': [9, 10]}

    def patch(self, remap):
        return patch_speech(self.raw, core.sha(self.raw), self.decoder, [remap], 9, 11)

    def test_native_container_roundtrip_changes_only_selected_object(self):
        patched = self.patch(self.remap)
        self.assertEqual(len(patched), len(self.raw) + 4)
        asset = next(o.assets_file for o in UnityPy.load(self.scene).objects)
        before = {k: core.sha(o.get_raw_data()) for k, o in asset.objects.items()}
        asset.objects[684].set_raw_data(patched)
        after = next(o.assets_file for o in UnityPy.load(asset.save()).objects)
        self.assertEqual(set(before), set(after.objects))
        self.assertEqual([k for k, o in after.objects.items() if core.sha(o.get_raw_data()) != before[k]], [684])
        self.assertEqual(after.objects[684].get_raw_data(), patched)
        with self.assertRaisesRegex(ValueError, 'Source GoalSprite changed'):
            patch_speech(patched, core.sha(self.raw), self.decoder, [self.remap], 9, 11)

    def test_wrong_indices_and_out_of_range_destination_rejected(self):
        changed = copy.deepcopy(self.remap)
        changed['expectedIndices'] = [5]
        with self.assertRaisesRegex(ValueError, 'Expected speech indices changed'):
            self.patch(changed)
        changed = copy.deepcopy(self.remap)
        changed['compiledIndices'] = [9, 11]
        with self.assertRaisesRegex(ValueError, 'outside appended rows'):
            self.patch(changed)

    def test_choice_sentinel_and_duplicate_assignment_rejected(self):
        changed = copy.deepcopy(self.remap)
        changed['expectedIndices'] = [-1]
        with self.assertRaisesRegex(ValueError, 'choice sentinel'):
            self.patch(changed)
        with self.assertRaisesRegex(ValueError, 'Unique node remaps'):
            patch_speech(self.raw, core.sha(self.raw), self.decoder, [self.remap, self.remap], 9, 11)

    def test_paired_builder_and_changed_carrier_rejection(self):
        from tools.build_dialogue_scene_plan import build
        plan = core.PROJECT / 'evidence/dialogue-row-plan-01'
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            root = Path(directory)
            report = build(plan, root / 'positive')
            self.assertEqual(report['changedObjects'], [684])
            self.assertEqual(report['verifiedObjects'], 723)
            shutil.copytree(plan, root / 'changed')
            carrier = root / 'changed/compiled-table.bin'
            carrier.write_bytes(carrier.read_bytes() + b'X')
            with self.assertRaisesRegex(ValueError, 'Compiled table changed'):
                build(root / 'changed', root / 'negative')
            self.assertFalse((root / 'negative').exists())


if __name__ == '__main__':
    unittest.main()
