import tempfile
import unittest
from pathlib import Path
from helltaker_localization import core
from tools.composed_bundle_runtime import PreparedSwap
from tools.dialogue_scene_runtime import applied


class DialogueSceneRollbackTests(unittest.TestCase):
    def swap(self, root):
        runtime = root / 'preview'
        runtime.mkdir()
        before = {'scene': b'old-scene', 'table': b'old-table'}
        after = {'scene': b'new-scene', 'table': b'new-table'}
        for name, value in before.items():
            (runtime / name).write_bytes(value)
        return PreparedSwap(runtime, root / 'backup', after,
                            {name: core.sha(value) for name, value in before.items()}), before, after

    def test_failure_between_writes_restores_both_files(self):
        with tempfile.TemporaryDirectory() as directory:
            swap, before, _ = self.swap(Path(directory))
            with self.assertRaisesRegex(RuntimeError, 'Injected bundle failure between writes'):
                with applied(swap, fail_after=1):
                    self.fail('A partially installed pair must not enter the game-launch body')
            for name, value in before.items():
                self.assertEqual((swap.root / name).read_bytes(), value)
                self.assertEqual(swap.receipt[name]['restoration'], 'passed')

    def test_positive_pair_and_body_failure_restore(self):
        with tempfile.TemporaryDirectory() as directory:
            swap, before, after = self.swap(Path(directory))
            with self.assertRaisesRegex(RuntimeError, 'launch failed'):
                with applied(swap):
                    for name, value in after.items():
                        self.assertEqual((swap.root / name).read_bytes(), value)
                    raise RuntimeError('launch failed')
            for name, value in before.items():
                self.assertEqual((swap.root / name).read_bytes(), value)

    def test_external_mutation_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            swap, before, _ = self.swap(Path(directory))
            with self.assertRaisesRegex(ValueError, 'rollback incomplete'):
                with applied(swap):
                    (swap.root / 'scene').write_bytes(b'owner-change')
            self.assertEqual((swap.root / 'scene').read_bytes(), b'owner-change')
            self.assertEqual((swap.root / 'table').read_bytes(), before['table'])
            self.assertEqual((swap.backup / 'scene').read_bytes(), before['scene'])


if __name__ == '__main__':
    unittest.main()
