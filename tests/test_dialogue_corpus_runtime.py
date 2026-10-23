import os
from pathlib import Path
import shutil
import tempfile
import unittest
from helltaker_localization import core
from tools.dialogue_corpus_runtime import verify


class CompleteDialogueCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        candidate_name = os.environ.get('HELLTAKER_CYRILLIC_TEST_CANDIDATE', 'ru-dialogue-native-002')
        cls.candidate = core.PROJECT / 'build' / candidate_name
        if not cls.candidate.exists():
            raise unittest.SkipTest('Build the complete Russian candidate for artifact integration tests')

    def copied_candidate(self, directory):
        output = Path(directory) / 'candidate'
        shutil.copytree(self.candidate, output, copy_function=os.link)
        return output

    def test_complete_candidate_positive_control(self):
        report = verify(self.candidate)
        self.assertEqual(len(report['files']), 76)
        self.assertEqual(report['counts']['remappedBodyNodes'], 402)

    def test_changed_payload_rejected_even_with_unmodified_manifest(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            candidate = self.copied_candidate(directory)
            target = candidate / 'files/local/m1.json'
            # Replace the hard link atomically; never edit its shared inode.
            core.atomic_write(target, target.read_bytes() + b'changed')
            with self.assertRaisesRegex(core.LocalizationError, 'Candidate payload differs from verified rebuild'):
                verify(candidate)

    def test_self_declared_report_changes_do_not_override_rebuild(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
            candidate = self.copied_candidate(directory)
            report = core.read_json(candidate / 'candidate.json')
            report['counts']['remappedBodyNodes'] = 401
            core.atomic_write(candidate / 'candidate.json', core.json_bytes(report))
            with self.assertRaisesRegex(core.LocalizationError, 'Candidate report differs from verified rebuild'):
                verify(candidate)


if __name__ == '__main__':
    unittest.main()
