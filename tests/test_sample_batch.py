"""Batch control tests; mocked child execution does not validate the game runner."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from helltaker_localization import core
from tools.run_sample_continuation_batch import main


class SampleBatchTests(unittest.TestCase):
    def test_menu_transition_controls_next_launch(self):
        evidence = core.PROJECT / 'evidence/sample-continuation-01-ja'
        for next_frame, expected_count in [('sample-menu.png', 2), ('after-advance.png', 1)]:
            with self.subTest(next_frame=next_frame), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                reference = root / 'reference.png'
                reference.write_bytes((evidence / 'sample-menu.png').read_bytes())
                plan = root / 'plan.json'
                plan.write_text(json.dumps({'menuReference': 'reference.png',
                    'menuReferenceSha256': core.sha(reference.read_bytes()),
                    'runs': [{'locale': locale, 'build': locale, 'output': 'run-' + locale}
                             for locale in ['vi', 'el']]}))
                result = root / 'result.json'

                def fake_run(command, **kwargs):
                    output = Path(command[command.index('--output') + 1])
                    output.mkdir()
                    (output / 'state.json').write_text(json.dumps({
                        'restoration': 'passed', 'fontPatch': {'restoration': 'passed'}}))
                    (output / 'sample-menu.png').write_bytes((evidence / next_frame).read_bytes())
                    return SimpleNamespace(returncode=0)

                with patch.object(core, 'PROJECT', root), \
                     patch('tools.run_sample_continuation_batch.binding'), \
                     patch('tools.run_sample_continuation_batch.subprocess.run', side_effect=fake_run) as child, \
                     patch('sys.argv', ['batch', '--plan', str(plan), '--output', str(result)]):
                    if next_frame == 'sample-menu.png':
                        main()
                    else:
                        with self.assertRaisesRegex(ValueError, 'Menu label'):
                            main()
                    self.assertEqual(child.call_count, expected_count)
                status = json.loads(result.read_text())['status']
                self.assertEqual(status, 'automated-pass-visual-review-pending' if expected_count == 2
                                 else 'stopped-on-first-failure')


if __name__ == '__main__':
    unittest.main()
