import struct
import unittest
from pathlib import Path
import UnityPy
from helltaker_localization import core
from tools.inventory_layout_contracts import font_data


class NativeLayoutContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/level0')
        raw = p.read_bytes()
        assert core.sha(raw) == core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')['level0']['sha256']
        cls.asset = next(o.assets_file for o in UnityPy.load(raw).objects)

    def test_dialogue_header_and_body_share_font_with_different_styles(self):
        header = font_data(self.asset.objects[404].get_raw_data())
        body = font_data(self.asset.objects[458].get_raw_data())
        self.assertEqual(header['font'], body['font'])
        self.assertEqual(body['font'], {'fileId': 2, 'pathId': 358})
        self.assertEqual((header['fontSize'], header['fontStyle']), (40, 1))
        self.assertEqual((body['fontSize'], body['fontStyle']), (36, 0))
        self.assertTrue(body['richText'])
        self.assertFalse(body['bestFit'])
        self.assertEqual((body['horizontalOverflow'], body['verticalOverflow'], body['lineSpacing']), (0, 0, 1.0))

    def test_malformed_boolean_and_overflow_rejected_at_native_boundary(self):
        raw = self.asset.objects[458].get_raw_data()
        graphic = (32 + struct.unpack_from('<i', raw, 28)[0] + 3) & ~3
        for offset, value, reason in [(76, 2, 'Boolean/padding'), (80, 9, 'overflow mode')]:
            bad = bytearray(raw)
            struct.pack_into('<I', bad, graphic + offset, value)
            with self.assertRaisesRegex(ValueError, reason):
                font_data(bad)

    def test_complete_inventory_cannot_promote_header_to_second_font(self):
        report = core.read_json(core.PROJECT / 'evidence/native-layout-inventory-01.json')
        bindings = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/font-bindings.json')['bindings']
        self.assertEqual({r['id'] for r in report['rows']}, {r['id'] for r in bindings})
        roles = []
        for row in report['rows']:
            for consumer in row.get('consumers', []):
                if consumer['class'] == 'GoalSprite' and consumer['field'] in ('.nameText', '.dialogueText'):
                    self.assertEqual(row['font'], 'sharedassets0.assets:358')
                    roles.append(consumer['field'])
        self.assertEqual(roles.count('.nameText'), 60)
        self.assertEqual(roles.count('.dialogueText'), 60)


if __name__ == '__main__':
    unittest.main()
