import unittest
from pathlib import Path
import UnityPy
from tools.settings_scene_probe import build
from tools.extract_scene_fields import Decoder
from helltaker_localization import core


class SettingsSceneTests(unittest.TestCase):
    def test_only_dormant_widget_activation_and_null_tail_change(self):
        path=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/level0')
        original=path.read_bytes();payload=build(original)
        a=next(o.assets_file for o in UnityPy.load(original).objects)
        b=next(o.assets_file for o in UnityPy.load(payload).objects)
        self.assertEqual({pid for pid in a.objects if a.objects[pid].get_raw_data()!=b.objects[pid].get_raw_data()},{14,24,411})
        decoder=Decoder(core.read_json(core.PROJECT/'evidence/unity-discovery-v2/game-fields.json'))
        old,_=decoder.fields(a.objects[411].get_raw_data(),32,'pauseMenu')
        new,_=decoder.fields(b.objects[411].get_raw_data(),32,'pauseMenu')
        old['buttonText']=old['buttonText'][:5]
        self.assertEqual(new,old)
        self.assertEqual(payload,build(original))
        with self.assertRaisesRegex(ValueError,'Settings scene source changed'):build(payload)
