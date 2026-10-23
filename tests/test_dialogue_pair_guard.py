import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from helltaker_localization import core
from tools.probe_dialogue_pair_guard import binding, inspect, DATA


class DialoguePairGuardTests(unittest.TestCase):
    def test_exact_pair_and_changed_input(self):
        candidate = core.PROJECT / 'build/dialogue-opening-probe-01/candidate'
        report = core.read_json(candidate / 'report.json')
        row = binding('compiled-opening-01', report)
        frame = core.PROJECT / row['referenceFrame']
        with tempfile.TemporaryDirectory() as directory:
            runtime = Path(directory)
            for name, source in [('local/m1.json', candidate / 'local/m1.json'),
                                 (DATA + 'level0', candidate / 'level0'),
                                 (DATA + 'sharedassets0.assets', core.PROJECT / 'build/ru-runtime' / (DATA + 'sharedassets0.assets'))]:
                target = runtime / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
            self.assertEqual(inspect(frame, 123, row, runtime)['status'], 'passed')
            # Keep the installed files correct, change only the guarded pixels.
            changed = runtime / 'changed.png'
            with Image.open(frame) as image:
                ImageDraw.Draw(image).rectangle((475, 580, 810, 645), fill='white')
                image.save(changed)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                inspect(changed, 123, row, runtime)
            (runtime / 'local/m1.json').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Installed pair input changed: local/m1.json'):
                inspect(frame, 123, row, runtime)
        report['compiledSceneSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Pair guard payload changed'):
            binding('compiled-opening-01', report)


if __name__ == '__main__':
    unittest.main()
