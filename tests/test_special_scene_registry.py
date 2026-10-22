import copy
import unittest
from tools import build_special_scene_registry as registry


class SpecialSceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original=registry.core.read_json(registry.core.PROJECT/'resources/special-scenes.json')

    def test_current_source_and_full_case_closures(self):
        result=registry.verify(self.original)
        self.assertEqual(result['cases'],15)
        self.assertEqual(result['uncoveredExternalIds'],0)
        self.assertEqual(result['uncoveredInitialDisplayIds'],0)
        self.assertFalse(result['editorialAcceptance'])
        self.assertFalse(result['runtimeAcceptance'])

    def test_swapped_choice_outcomes_rejected_even_with_updated_fingerprint(self):
        changed=copy.deepcopy(self.original)
        node=next(n for c in changed['cases'] for n in c['dialogueNodes'] if n['id']=='level1:684:dialogueArray[1]')
        self.assertEqual(node['outcomes'],[2,4])
        node['outcomes']=[4,2]
        changed['fingerprint']=registry.core.fingerprint({k:v for k,v in changed.items() if k!='fingerprint'})
        with self.assertRaisesRegex(ValueError,'complete source/closure bindings'):
            registry.verify(changed)

    def test_omitted_initial_display_field_rejected(self):
        changed=copy.deepcopy(self.original)
        case=next(c for c in changed['cases'] if c['id']=='native-initial-variants')
        fields=registry.core.read_json(registry.core.PROJECT/'resources/initial-text-classification.json')['records']
        key=next(r['id'] for r in fields if r['source']=='High')
        del case['sourceBindings'][key]
        with self.assertRaisesRegex(ValueError,'complete source/closure bindings'):
            registry.verify(changed)
