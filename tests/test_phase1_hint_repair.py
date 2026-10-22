import tempfile
import unittest
from pathlib import Path
from tools.build_phase1_hint_repair import build, PROJECT


class PhaseOneRepairTests(unittest.TestCase):
    def test_real_source_and_changed_source_rejection(self):
        source = PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data'
        with tempfile.TemporaryDirectory(dir=PROJECT / 'build') as directory:
            root = Path(directory)
            report = build(source, root / 'positive')
            self.assertEqual(report['changedObject'], 'level21:62')
            self.assertTrue(report['allOtherObjectsByteExact'])
            # Keep earlier assembly/input guards satisfied, then change only the scene.
            fixture = root / 'input'
            fixture.mkdir()
            (fixture / 'Managed').symlink_to(source / 'Managed', target_is_directory=True)
            (fixture / 'globalgamemanagers').symlink_to(source / 'globalgamemanagers')
            (fixture / 'level21').write_bytes((root / 'positive/level21').read_bytes())
            with self.assertRaisesRegex(ValueError, 'Original source mismatch: level21'):
                build(fixture, root / 'negative')
            self.assertFalse((root / 'negative').exists())

    def test_output_guards(self):
        source = PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data'
        for output in (source / 'new-repair', PROJECT / 'outside-build', PROJECT / 'build'):
            with self.assertRaisesRegex(ValueError, 'Choose a new output'):
                build(source, output)


if __name__ == '__main__':
    unittest.main()
