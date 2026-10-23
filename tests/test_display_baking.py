import json
import copy
import unittest
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_baking import bake_clusters, ClusterPool, raster_width_bound


class ClusterBakingTests(unittest.TestCase):
    def test_raster_bound_covers_mixed_rounding_and_late_negative_bearing(self):
        from itertools import product
        import math
        parts = [{'advance': 15, 'bounds': [0, -2, 15, 5]},
                 {'advance': 15, 'bounds': [-30, -2, 10, 5]},
                 {'advance': 15, 'bounds': [0, -2, 30, 5]}]
        bound = raster_width_bound(parts, 10, 1)
        for rounding in product((math.floor, math.ceil), repeat=len(parts)):
            cursor = left = right = 0
            for part, round_advance in zip(parts, rounding):
                left = min(left, cursor + math.floor(part['bounds'][0] / 10))
                right = max(right, cursor + math.ceil(part['bounds'][2] / 10))
                cursor += round_advance(part['advance'] / 10)
            self.assertLessEqual(max(cursor, right) - left, bound)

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

    def test_scaled_clusters_preserve_positioned_geometry(self):
        from helltaker_localization.display_layout import layout_block, LayoutBudget
        text = self.layout['lines'][1]['logical']
        small = layout_block([{'id': 'a', 'text': text}], self.donor, 'ar', LayoutBudget(960, 120, 60, 33))['lines'][0]
        target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
        parts = bake_clusters(target, donor, small, 0xE100, 36, display_scale=33/36)
        width = sum(p['advance'] for p in parts) * 36 / target['head'].unitsPerEm
        self.assertLessEqual(abs(width - small['advancePx']), 36 / target['head'].unitsPerEm)
        expected = [g for r in small['shaped']['runsInVisualOrder'] for g in r['glyphs']]
        self.assertEqual([g for p in parts for g in p['sourceGlyphs']], expected)
        baseline_target = TTFont(BytesIO(self.target))
        baseline_parts = bake_clusters(baseline_target, donor, self.layout['lines'][1], 0xE100, 36)
        def points(font, entries):
            cursor, result = 0, []
            for part in entries:
                coords, _, _ = font['glyf'][part['glyph']].getCoordinates(font['glyf'])
                result.extend((x + cursor, y) for x, y in coords)
                cursor += part['advance']
            return result
        actual, baseline = points(target, parts), points(baseline_target, baseline_parts)
        self.assertEqual(len(actual), len(baseline))
        self.assertLessEqual(max(abs(a - b * 33/36) for p, q in zip(actual, baseline) for a, b in zip(p, q)), 2)
        for invalid in (0, -1, 1.1, float('nan')):
            with self.assertRaisesRegex(ValueError, 'Display scale'):
                bake_clusters(target, donor, small, 0xE200, 36, display_scale=invalid)

    def test_repeated_lines_reuse_full_pool_and_keep_occurrence_mapping(self):
        target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
        pool = ClusterPool(target)
        line = self.layout['lines'][0]
        first = bake_clusters(target, donor, line, 0xE100, 36, pool)
        count = len(pool.entries)
        pool.last = pool.next_codepoint - 1  # No free slot, existing shapes remain legal.
        before = list(target.getGlyphOrder())
        for _ in range(100):
            again = bake_clusters(target, donor, line, 0xE100, 36, pool)
            self.assertEqual(again, first)
        self.assertEqual(len(pool.entries), count)
        self.assertEqual(pool.occurrences, len(first) * 101)
        self.assertEqual(before, target.getGlyphOrder())
        changed = copy.deepcopy(line)
        changed['shaped']['runsInVisualOrder'][0]['glyphs'][0]['advance'][0] += 64
        with self.assertRaisesRegex(ValueError, 'Cluster pool capacity exceeded'):
            bake_clusters(target, donor, changed, 0xE100, 36, pool)
        self.assertEqual(before, target.getGlyphOrder())

    def test_reserved_codes_preserved_and_mutated_owned_mapping_rejected(self):
        target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
        existing = target.getBestCmap()[ord('A')]
        for table in target['cmap'].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[0xE100] = existing
        pool = ClusterPool(target)
        first = bake_clusters(target, donor, self.layout['lines'][0], 0xE100, 36, pool)
        self.assertEqual(target.getBestCmap()[0xE100], existing)
        self.assertEqual(first[0]['codepoint'], 0xE101)
        glyph = first[0]['glyph']
        advance, bearing = target['hmtx'][glyph]
        target['hmtx'][glyph] = (advance + 1, bearing)
        with self.assertRaisesRegex(ValueError, 'Allocated cluster mapping changed'):
            bake_clusters(target, donor, self.layout['lines'][0], 0xE100, 36, pool)

    def test_code_reserved_only_in_secondary_unicode_cmap_is_not_overwritten(self):
        target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
        best = target.getBestCmap()
        from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
        # The source font shares its Unicode cmap dictionary. Add an independent
        # lower-priority subtable to exercise a reservation hidden from the best one.
        secondary = CmapSubtable.newSubtable(4)
        secondary.platformID, secondary.platEncID, secondary.language = 0, 0, 0
        secondary.cmap = dict(best)
        secondary.cmap[0xE100] = best[ord('A')]
        target['cmap'].tables.append(secondary)
        self.assertNotIn(0xE100, target.getBestCmap())
        pool = ClusterPool(target)
        first = bake_clusters(target, donor, self.layout['lines'][0], 0xE100, 36, pool)
        self.assertEqual(first[0]['codepoint'], 0xE101)
        self.assertEqual(secondary.cmap[0xE100], best[ord('A')])

    def test_pooled_serialized_geometry_matches_unpooled_occurrences(self):
        def compile_occurrences(reuse):
            target, donor = TTFont(BytesIO(self.target)), TTFont(BytesIO(self.donor))
            pool = ClusterPool(target) if reuse else None
            rows, count = [], 0
            for line in self.layout['lines'] * 2:
                row = bake_clusters(target, donor, line, 0xE100 + count, 36, pool)
                rows.append(row)
                count += len(row)
            target['maxp'].recalc(target)
            target['hhea'].recalc(target)
            target.recalcBBoxes = False
            data = BytesIO(); target.save(data)
            saved = TTFont(BytesIO(data.getvalue()))
            result = []
            for row in rows:
                cursor, points = 0, []
                for part in row:
                    glyph = saved['glyf'][saved.getBestCmap()[part['codepoint']]]
                    coords, _, flags = glyph.getCoordinates(saved['glyf'])
                    points.extend((x + cursor, y, flag) for (x, y), flag in zip(coords, flags))
                    cursor += saved['hmtx'][part['glyph']][0]
                result.append((cursor, points))
            return result
        self.assertEqual(compile_occurrences(True), compile_occurrences(False))


if __name__ == '__main__':
    unittest.main()
