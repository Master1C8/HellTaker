import json
import shutil
import tempfile
import unittest
from pathlib import Path
from helltaker_localization import core
from tools.build_shaped_carrier_probe import create
from tools.build_dialogue_scene_plan import build
from tools.dialogue_scene_runtime import prepare,applied

class ShapedCarrierArtifactTests(unittest.TestCase):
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
