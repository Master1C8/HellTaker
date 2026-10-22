import tempfile
import unittest
from pathlib import Path
from tools.composed_bundle_runtime import PreparedSwap
from helltaker_localization.core import sha


class SwapTests(unittest.TestCase):
    def fixture(self, directory):
        root=Path(directory)/'preview'; root.mkdir()
        for name in ('a','b','c'): (root/name).write_bytes(b'old')
        return root, PreparedSwap(root,Path(directory)/'backup',
                                  {n:b'new' for n in ('a','b','c')},
                                  {n:sha(b'old') for n in ('a','b','c')})

    def test_complete_apply_and_restore(self):
        with tempfile.TemporaryDirectory() as directory:
            root,swap=self.fixture(directory)
            swap.apply()
            self.assertTrue(all((root/n).read_bytes()==b'new' for n in ('a','b','c')))
            self.assertTrue(swap.restore())
            self.assertTrue(all((root/n).read_bytes()==b'old' for n in ('a','b','c')))

    def test_partial_failure_restores_written_and_unwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root,swap=self.fixture(directory)
            with self.assertRaisesRegex(RuntimeError,'between writes'): swap.apply(fail_after=2)
            self.assertEqual((root/'a').read_bytes(),b'new')
            self.assertEqual((root/'c').read_bytes(),b'old')
            self.assertTrue(swap.restore())
            self.assertTrue(all((root/n).read_bytes()==b'old' for n in ('a','b','c')))

    def test_external_mutation_preserved_other_files_restored(self):
        with tempfile.TemporaryDirectory() as directory:
            root,swap=self.fixture(directory); swap.apply()
            (root/'b').write_bytes(b'owner')
            self.assertFalse(swap.restore())
            self.assertEqual((root/'b').read_bytes(),b'owner')
            self.assertEqual((root/'a').read_bytes(),b'old')
            self.assertEqual((root/'c').read_bytes(),b'old')
            self.assertEqual((Path(directory)/'backup/b').read_bytes(),b'old')

    def test_baseline_race_rejected_before_first_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root,swap=self.fixture(directory)
            (root/'c').write_bytes(b'owner')
            with self.assertRaisesRegex(ValueError,'changed after preparation'): swap.apply()
            self.assertEqual((root/'a').read_bytes(),b'old')
