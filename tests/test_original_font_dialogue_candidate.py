import os
from pathlib import Path
import shutil
import tempfile
import unittest
from helltaker_localization import core
from tools.dialogue_corpus_runtime import verify


class OriginalFontDialogueCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        candidate_name=os.environ.get('HELLTAKER_ORIGINAL_FONT_TEST_CANDIDATE','fr-dialogue-native-004')
        cls.candidate=core.PROJECT/'build'/candidate_name
        if not cls.candidate.exists():
            raise unittest.SkipTest('Build the selected original-font native candidate for artifact integration checks')

    def copied_candidate(self,directory):
        target=Path(directory)/'candidate'
        shutil.copytree(self.candidate,target,copy_function=os.link)
        return target

    def test_payload_edit_cannot_pass_the_bound_rebuild(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as directory:
            candidate=self.copied_candidate(directory)
            target=candidate/'files/local/m1.json'
            core.atomic_write(target,target.read_bytes()+b'changed')
            with self.assertRaisesRegex(core.LocalizationError,'Candidate payload differs from verified rebuild'):
                verify(candidate)

    def test_self_declared_original_font_change_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as directory:
            candidate=self.copied_candidate(directory)
            report=core.read_json(candidate/'candidate.json')
            report['font']['changed']=True
            core.atomic_write(candidate/'candidate.json',core.json_bytes(report))
            with self.assertRaisesRegex(core.LocalizationError,'Candidate report differs from verified rebuild'):
                verify(candidate)
