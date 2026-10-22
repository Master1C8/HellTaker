"""Diagnostic cluster baking; source Unicode and shaping records stay unchanged."""
from itertools import groupby
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def bake_clusters(target, donor, line, first_codepoint, font_size):
    """Preserve positioned outlines with cumulative (not per-glyph) rounding.

    One native glyph contains each contiguous HarfBuzz cluster. Horizontal ink
    may overhang its advance: padding each cluster would break Arabic joining.
    Only the whole line receives its measured left-overhang padding.
    """
    scale = target['head'].unitsPerEm / donor['head'].unitsPerEm
    shift = -min(0, line['inkBoundsPx'][0]) * target['head'].unitsPerEm / font_size
    glyph_set, order = donor.getGlyphSet(), donor.getGlyphOrder()
    cursor, emitted = 0, 0
    result = []
    for run in line['shaped']['runsInVisualOrder']:
        for cluster, group in groupby(run['glyphs'], key=lambda g: g['sourceClusterUtf16']):
            group = list(group)
            cp = first_codepoint + len(result)
            if not 0xE100 <= cp <= 0xF8FF or cp in target.getBestCmap():
                raise ValueError('PUA collision or diagnostic capacity exceeded')
            name = f'vnShapedCluster{cp:04X}'
            if name in target.getGlyphOrder():
                raise ValueError('Glyph-name collision')
            pen = TTGlyphPen(None)
            start = cursor
            for item in group:
                if item['advance'][1] or item['advance'][0] < 0:
                    raise ValueError('Unsupported cluster advance')
                recording = DecomposingRecordingPen(glyph_set)
                glyph_set[order[item['glyphId']]].draw(recording)
                recording.replay(TransformPen(pen, (scale, 0, 0, scale,
                    (cursor + item['offset'][0]) * scale + shift - emitted,
                    item['offset'][1] * scale)))
                cursor += item['advance'][0]
            end = round(cursor * scale + shift)
            advance = end - emitted
            if not 0 <= advance <= 65535:
                raise ValueError('Cluster advance out of native range')
            glyph = pen.glyph()
            target['glyf'][name] = glyph
            glyph.recalcBounds(target['glyf'])
            bounds = [getattr(glyph, key, 0) for key in ('xMin', 'yMin', 'xMax', 'yMax')]
            if any(not -32768 <= n <= 32767 for n in bounds):
                raise ValueError('Cluster TrueType coordinate overflow')
            target['hmtx'][name] = (advance, bounds[0])
            for table in target['cmap'].tables:
                if table.isUnicode() and table.format in (4, 12):
                    table.cmap[cp] = name
            result.append({'codepoint': cp, 'glyph': name, 'advance': advance,
                           'bounds': bounds, 'sourceClusterUtf16': cluster,
                           'direction': run['direction'], 'sourceGlyphs': group,
                           'donorStart': start, 'nativeStart': emitted})
            emitted = end
    return result
