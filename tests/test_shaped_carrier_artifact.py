import json
import shutil
import tempfile
import unittest
import struct
import UnityPy
from pathlib import Path
from helltaker_localization import core
from tools.build_shaped_carrier_probe import create
from tools.build_dialogue_scene_plan import build
from tools.dialogue_scene_runtime import prepare,applied
from tools.extract_scene_fields import Decoder

class ShapedCarrierArtifactTests(unittest.TestCase):
    def test_opening_alias_changes_real_trigger_node_and_preserves_introduction(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as tmp:
            root=Path(tmp)
            create('ar',root/'probe',opening=True)
            plan=core.read_json(root/'probe/plan/review.json')
            asset=next(o.assets_file for o in UnityPy.load((root/'probe/candidate/level0').read_bytes()).objects)
            raw=asset.objects[414].get_raw_data()
            start=(32+struct.unpack_from('<i',raw,28)[0]+3)&~3
            fields,end=Decoder(core.read_json(core.PROJECT/'evidence/unity-discovery-v2/game-fields.json')).fields(raw,start,'GoalSprite')
            self.assertEqual(end,len(raw))
            # OnTriggerEnter2D for chapter x dispatches Dialogue(8), not 0.
            self.assertEqual(fields['chapterNumber'],'x')
            self.assertEqual(fields['dialogueArray'][8]['talkText'],plan['remaps'][0]['compiledIndices'])
            self.assertEqual(fields['dialogueArray'][8]['outcome'],[0])
            self.assertEqual(fields['dialogueArray'][0]['talkText'],[1,2])
            # The formerly accepted alias has valid source indices but targets
            # the later introduction. Reject at the route boundary before output.
            plan['remaps'][0].update(nodeId='level0:414:dialogueArray[0]',expectedIndices=[1,2])
            plan['diagnosticEntryAlias']['to']='level0:414:dialogueArray[0]'
            (root/'probe/plan/review.json').write_bytes(core.json_bytes(plan))
            with self.assertRaisesRegex(ValueError,'actual trigger entry'):
                build(root/'probe/plan',root/'rejected')
            self.assertFalse((root/'rejected').exists())

    def test_native_trio_rebuild_and_all_write_boundaries_restore(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as tmp:
            root=Path(tmp)
            report=create('ar',root/'probe')
            self.assertEqual(report['changedObjects'],[414])
            self.assertEqual(report['fontAsset']['asset'],'sharedassets0.assets')
            # Real preview bytes, no process launch. Rebuild and source identities
            # are checked by prepare; every write boundary must restore all files.
            for count in (1,2,3):
                swap,verified=prepare(root/'probe/candidate',core.PROJECT/'build/ru-runtime',root/f'backup-{count}')
                self.assertEqual(len(swap.rows),3)
                with self.assertRaisesRegex(RuntimeError,'Injected bundle failure between writes'):
                    with applied(swap,fail_after=count):
                        self.fail('Failure must precede runtime entry')
                self.assertTrue(all(r['restoration']=='passed' for r in swap.receipt.values()))
            shutil.copytree(root/'probe/plan',root/'bad-plan')
            plan=core.read_json(root/'bad-plan/review.json')
            plan['displayFontSha256']='0'*64
            (root/'bad-plan/review.json').write_bytes(core.json_bytes(plan))
            with self.assertRaisesRegex(ValueError,'Carrier/font fingerprint mismatch'):
                build(root/'bad-plan',root/'rejected')
            self.assertFalse((root/'rejected').exists())
            del plan['displayFontSha256']
            (root/'bad-plan/review.json').write_bytes(core.json_bytes(plan))
            with self.assertRaisesRegex(ValueError,'Encoded carrier requires a bound font'):
                build(root/'bad-plan',root/'rejected')
