import unittest

from tools.build_scene_contract import local_routes, outcome_route, trigger_entries


class SceneRouteTests(unittest.TestCase):
    def test_choice_control_is_not_ordinary_control(self):
        self.assertEqual(outcome_route(101, True)['kind'], 'widget')
        self.assertEqual(outcome_route(101, False)['kind'], 'restart')
        self.assertEqual(outcome_route(1002, True)['kind'], 'no-dialogue-dispatch')
        self.assertEqual(outcome_route(1002, False),
                         {'kind': 'dialogue', 'index': 2, 'startsSong': True})

    def test_trigger_variants(self):
        self.assertEqual(trigger_entries('x'), [8])
        self.assertEqual(trigger_entries('xxx'), [10])
        self.assertEqual(trigger_entries('dlcIntro'), [0, 2])
        self.assertEqual(trigger_entries('I'), [0])

    def test_terminal_preserves_unvisited_tail(self):
        elements = [{'talkText': [2], 'outcome': [1]},
                    {'talkText': [3], 'outcome': [104]},
                    {'talkText': [12], 'outcome': [2]}]
        result = local_routes(elements, 'I')
        self.assertEqual(result['indices'], [0, 1])
        self.assertEqual(result['outsideTriggerClosure'], [2])
        self.assertEqual(result['invalidDialogueTargets'], [])
        # Change only the dispatch; the previously unvisited node is now reached.
        elements[1]['outcome'] = [2]
        self.assertEqual(local_routes(elements, 'I')['indices'], [0, 1, 2])

    def test_invalid_target_is_not_silently_treated_as_terminal(self):
        elements = [{'talkText': [-1], 'outcome': [-2, 1]},
                    {'talkText': [0], 'outcome': [888]}]
        result = local_routes(elements, 'I')
        self.assertEqual(result['indices'], [0, 1])
        self.assertEqual(result['invalidDialogueTargets'], [-2])


if __name__ == '__main__':
    unittest.main()
