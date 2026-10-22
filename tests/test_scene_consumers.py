import unittest
from tools.review_scene_consumers import build, destinations


class ConsumerReviewTests(unittest.TestCase):
    def test_original_choices_keep_different_meanings_and_results(self):
        report=build()
        self.assertEqual(len(report['choiceOptions']),37)
        choices={x['sourceId']:x for x in report['choiceOptions']}
        self.assertEqual(choices['local/6h.json:L0014']['closure']['terminalRoutes'],
                         [{'kind':'close-dialogue','control':888}])
        self.assertEqual(choices['local/6h.json:L0015']['closure']['terminalRoutes'],
                         [{'kind':'restart-current','control':666}])
        self.assertEqual(choices['local/m1.json:L0006']['route'],{'kind':'widget','control':101})
        self.assertEqual(report['ordinaryContinuationControls']['101']['restartArgument'],1)
        self.assertEqual(report['ordinaryContinuationControls']['102']['restartArgument'],0)
        self.assertEqual(choices['local/11_1.json:L0030']['route'],choices['local/11_1.json:L0031']['route'])
        self.assertNotEqual(choices['local/11_1.json:L0030']['option'],choices['local/11_1.json:L0031']['option'])

    def test_cycle_does_not_erase_reachable_terminal(self):
        nodes=[{'effectiveRoutes':[{'kind':'dialogue','index':0},{'kind':'dialogue','index':1}]},
               {'effectiveRoutes':[{'kind':'close-dialogue','control':888}]}]
        result=destinations(nodes,{'kind':'dialogue','index':0})
        self.assertEqual(result['nodeIndices'],[0,1])
        self.assertEqual(result['terminalRoutes'],[{'kind':'close-dialogue','control':888}])

    def test_invalid_node_is_not_accepted_as_terminal(self):
        with self.assertRaisesRegex(ValueError,'Unresolved dialogue target'):
            destinations([{'effectiveRoutes':[]}],{'kind':'dialogue','index':1})
