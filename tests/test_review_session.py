import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from helltaker_localization import core
from tools.review_session import review_session


class ReviewSessionTests(unittest.TestCase):
    def test_changed_reviewed_frame_rejects_before_input(self):
        with tempfile.TemporaryDirectory() as temp:
            run=Path(temp)
            (run/'frame.png').write_bytes(b'changed')
            (run/'command-01.json').write_bytes(core.json_bytes(dict(action='return',
                observedState='reviewed opening',reference='frame.png',sha256='0'*64,crops=[[420,585,865,615]])))
            process=Mock(pid=123);process.poll.return_value=None
            capture=Mock()
            with patch('tools.review_session.subprocess.run') as execute:
                with self.assertRaisesRegex(ValueError,'Reviewed frame changed'):
                    review_session(run,process,capture,run/'helper')
                execute.assert_not_called();capture.assert_not_called()

    def test_reviewed_input_and_finish(self):
        reference=core.PROJECT/'evidence/shaped-carrier-live-02-ar/native-window.png'
        with tempfile.TemporaryDirectory() as temp:
            run=Path(temp);(run/'frame.png').write_bytes(reference.read_bytes())
            (run/'command-01.json').write_bytes(core.json_bytes(dict(action='return',
                observedState='reviewed opening',reference='frame.png',sha256=core.sha(reference.read_bytes()),
                crops=[[420,585,865,615]],verticalTolerance=8)))
            (run/'command-02.json').write_bytes(core.json_bytes(dict(action='finish')))
            process=Mock(pid=123);process.poll.return_value=None
            def capture(path):path.write_bytes(reference.read_bytes())
            with patch('tools.review_session.subprocess.run') as execute, patch('tools.review_session.time.sleep'):
                review_session(run,process,capture,run/'helper')
                execute.assert_called_once()
                receipt=core.read_json(run/'action-guard-01.json')
                self.assertEqual(receipt['verticalAlignment'],0)
                self.assertEqual(receipt['cropErrors'],[0.0])
