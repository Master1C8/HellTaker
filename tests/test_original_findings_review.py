import copy
import json
import unittest
from pathlib import Path
from tools.assemble_source_inventory import validate_findings_review, validate_review_evidence

ROOT = Path(__file__).resolve().parents[1]


class OriginalFindingsReviewTests(unittest.TestCase):
    def setUp(self):
        read = lambda p: json.loads((ROOT / p).read_text())
        self.scene = read('evidence/scene-fields-v2/scene-contract-v4.json')
        self.files = read('evidence/unity-discovery-v2/source-files.json')
        self.review = read('resources/original-findings-review.json')
        self.evidence = {p:read(p) for p in self.review['inputSha256']}

    def test_complete_review_matches_positive_control(self):
        counts = validate_findings_review(self.scene,self.review,self.files)
        self.assertEqual(counts, {'retained-inactive':5,'retained-outside-reviewed-routes':11,
                                 'disabled-invalid-offboard-hint':2})
        validate_review_evidence(self.review,self.evidence)

    def test_duplicate_or_missing_findings_rejected(self):
        for duplicate in (False,True):
            review = copy.deepcopy(self.review)
            review['findings'].pop()
            if duplicate:
                review['findings'].append(review['findings'][0])
            with self.assertRaisesRegex(ValueError,'finding coverage mismatch'):
                validate_findings_review(self.scene,review,self.files)

    def test_broader_scene_write_rejected(self):
        review = copy.deepcopy(self.review)
        review['nativeRepairExceptions'][0]['object'] = 'level21:65'
        with self.assertRaisesRegex(ValueError,'Unexpected scene repair fields'):
            validate_findings_review(self.scene,review,self.files)

    def test_wrong_candidate_cannot_borrow_runtime_receipt(self):
        review = copy.deepcopy(self.review)
        review['nativeRepairExceptions'][0]['candidateSha256'] = '0'*64
        validate_findings_review(self.scene,review,self.files)
        with self.assertRaisesRegex(ValueError,'Runtime repair fingerprint mismatch'):
            validate_review_evidence(review,self.evidence)

    def test_known_required_gap_prevents_acceptance(self):
        review = copy.deepcopy(self.review)
        review['missingRequiredLinesForReviewedRoutes'] = True
        with self.assertRaisesRegex(ValueError,'Required source gaps remain'):
            validate_findings_review(self.scene,review,self.files)


if __name__ == '__main__':
    unittest.main()
