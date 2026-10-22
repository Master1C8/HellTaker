import unittest
from tools.review_phase6_routes import closure


def node(target, choices=None):
    return {'oneliner': choices or [], 'outcome': [target]}


class PhaseSixRouteTests(unittest.TestCase):
    def test_disconnected_chain_is_not_reached(self):
        nodes = [node(1), node(104), node(3), node(2)]
        self.assertEqual(closure(nodes, [0]), ([0, 1], [104]))
        self.assertEqual(closure(nodes, [0, 2]), ([0, 1, 2, 3], [104]))

    def test_control_and_music_offset_boundaries(self):
        for control in [100, 104, 999, 1000]:
            self.assertEqual(closure([node(control)], [0]), ([0], [control]))
        self.assertEqual(closure([node(1001), node(104)], [0]), ([0, 1], [104]))

    def test_unsupported_reachable_choice_and_bad_target_fail(self):
        with self.assertRaisesRegex(ValueError, 'choice/branch'):
            closure([node(104, [1])], [0])
        for nodes, seeds in [([node(-1)], [0]), ([node(1)], [0]), ([node(104)], [2])]:
            with self.assertRaisesRegex(ValueError, 'outside array'):
                closure(nodes, seeds)


if __name__ == '__main__':
    unittest.main()
