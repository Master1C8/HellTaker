import unittest
from tools.inspect_audio_contract import timing_contract
from helltaker_localization import core


class AudioTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.il=(core.PROJECT/'evidence/scene-fields-v2/all-game-qualified-v2.il.txt').read_text()

    def test_current_dialogue_input_and_audio_boundaries(self):
        result=timing_contract(self.il)
        self.assertEqual(result['dialogueMethod'],'GoalSprite+<Dialogue>d__58::MoveNext')
        self.assertEqual(len(result['audioCalls']),16)
        report=core.read_json(core.PROJECT/'evidence/audio-source-contract-01.json')
        self.assertEqual(report['timing'],result)

    def test_audio_length_dependency_requires_new_review(self):
        changed=self.il.replace('METHOD GoalSprite+<Dialogue>d__58::MoveNext\n',
                               'METHOD GoalSprite+<Dialogue>d__58::MoveNext\nffff callvirt AudioClip::get_length\n')
        with self.assertRaisesRegex(ValueError,'duration/cursor consumer'):
            timing_contract(changed)

    def test_audio_completion_in_dialogue_requires_new_review(self):
        changed=self.il.replace('METHOD GoalSprite+<Dialogue>d__58::MoveNext\n',
                               'METHOD GoalSprite+<Dialogue>d__58::MoveNext\nffff callvirt AudioSource::get_isPlaying\n')
        with self.assertRaisesRegex(ValueError,'completion consumer scope'):
            timing_contract(changed)

    def test_missing_input_transition_rejected(self):
        with self.assertRaisesRegex(ValueError,'Dialogue completion contract changed'):
            timing_contract(self.il.replace('stfld waitingForInput','stfld unrelatedFlag'))
