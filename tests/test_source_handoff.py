import copy
import unittest
from tools.verify_source_handoff import verify_bindings
from helltaker_localization import core


class SourceHandoffTests(unittest.TestCase):
    def test_current_evidence_and_changed_dependency(self):
        receipt=core.read_json(core.PROJECT/'resources/source-handoff.json')
        verify_bindings(receipt)
        changed=copy.deepcopy(receipt)
        changed['evidenceSha256']['resources/source.json']='0'*64
        with self.assertRaisesRegex(ValueError,'dependency changed: resources/source.json'):
            verify_bindings(changed)

    def test_unaccepted_receipt_does_not_pass_on_hashes(self):
        receipt=core.read_json(core.PROJECT/'resources/source-handoff.json')
        receipt['status']='needs-review'
        with self.assertRaisesRegex(ValueError,'handoff not accepted'):
            verify_bindings(receipt)
