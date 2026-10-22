import json
import unittest
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_baking import bake_clusters


class ClusterBakingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Read the untouched original, independent of any temporary probe run.
        path = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets')
        blob = path.read_bytes()
        expected = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256']
        assert core.sha(blob) == expected
        asset = next(o.assets_file for o in UnityPy.load(blob).objects)
        cls.target = bytes(asset.objects[358].read_typetree()['m_FontData'])
        cls.donor = bytes(asset.objects[359].read_typetree()['m_FontData'])
        reference = core.PROJECT / 'evidence/shaped-native-review-01/ar-dialogue'
        cls.reference = TTFont(reference / 'probe-font.ttf')
        cls.layout = json.loads((reference / 'patch.json').read_text())['layout']

    def test_cluster_partition_preserves_whole_line_geometry_and_source_sequence(self):
        for index, line in enumerate(self.layout['lines']):
            target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
            parts = bake_clusters(target, donor, line, 0xE100, 36)
            target['maxp'].recalc(target)
            target['hhea'].recalc(target)
            target.recalcBBoxes = False
            output = BytesIO()
            target.save(output)
            reread = TTFont(BytesIO(output.getvalue()))
            coordinates, flags, cursor = [], [], 0
            for part in parts:
                glyph = reread['glyf'][part['glyph']]
                points, _, point_flags = glyph.getCoordinates(reread['glyf'])
                coordinates.extend((x + cursor, y) for x, y in points)
                flags.extend(point_flags)
                cursor += reread['hmtx'][part['glyph']][0]
            reference = self.reference['glyf'][f'vnBidiLine{index}']
            points, _, expected_flags = reference.getCoordinates(self.reference['glyf'])
            self.assertEqual(flags, list(expected_flags))
            self.assertEqual(len(coordinates), len(points))
            self.assertLessEqual(max(abs(a - b) for p, q in zip(coordinates, points) for a, b in zip(p, q)), 1)
            expected = [g for run in line['shaped']['runsInVisualOrder'] for g in run['glyphs']]
            self.assertEqual([g for part in parts for g in part['sourceGlyphs']], expected)
            scale = target['head'].unitsPerEm / donor['head'].unitsPerEm
            self.assertLessEqual(abs(cursor - sum(g['advance'][0] for g in expected) * scale), 1)
            self.assertGreater(len(parts), 2)

    def test_collision_rejected_before_first_glyph_mutation(self):
        target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
        line = self.layout['lines'][0]
        bake_clusters(target, donor, line, 0xE100, 36)
        before = list(target.getGlyphOrder())
        with self.assertRaisesRegex(ValueError, 'PUA collision'):
            bake_clusters(target, donor, line, 0xE100, 36)
        self.assertEqual(before, target.getGlyphOrder())


if __name__ == '__main__':
    unittest.main()
