import unittest
from tools.classify_managed_literals import classify, generate


class ManagedLiteralTests(unittest.TestCase):
    def test_comparison_owns_operand_before_later_animation_call(self):
        following = ['000b call String::op_Equality', '0010 brfalse.s 16',
                     '0012 ldarg.0', '0013 ldfld animator', '0018 ldstr "spike"',
                     '001d callvirt Animator::SetTrigger']
        self.assertEqual('collision-tag-or-direction-key',
                         classify('WaveSpike::OnTriggerEnter2D', 'spikeIgniter', [], following))
        self.assertEqual('animation-parameter',
                         classify('WaveSpike::OnTriggerEnter2D', 'spike', [], following[-1:]))

    def test_unknown_consumer_stops(self):
        with self.assertRaisesRegex(ValueError, 'Unclassified literal'):
            classify('New::Method', 'New display text', [], ['0005 call New::Unknown'])

    def test_complete_pinned_assembly_has_no_unclassified_literals(self):
        result = generate()
        self.assertEqual(177, len(result['records']))
        roles = {r['source']: r['role'] for r in result['records']}
        for value in ['gigachain', 'spikeIgniter']:
            self.assertEqual('collision-tag-or-direction-key', roles[value])


if __name__ == '__main__':
    unittest.main()
