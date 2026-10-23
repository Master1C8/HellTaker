"""Diagnostic cluster baking; source Unicode and shaping records stay unchanged."""
from itertools import groupby
import math
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def raster_width_bound(parts, units_per_em, native_size):
    """Conservative integer-pixel advances, including bearings and ink bounds.

    Unity's dynamic glyph metrics may round each advance independently. This
    bound covers floor/nearest/ceil rounding; it is not an inferred exact rule.
    """
    scale = native_size / units_per_em
    minimum_cursor = maximum_cursor = left = right = 0
    for part in parts:
        left = min(left, minimum_cursor + math.floor(part['bounds'][0] * scale))
        right = max(right, maximum_cursor + math.ceil(part['bounds'][2] * scale))
        minimum_cursor += math.floor(part['advance'] * scale)
        maximum_cursor += math.ceil(part['advance'] * scale)
    return max(maximum_cursor, right) - left


class ClusterPool:
    """Deterministic per-font reuse by serialized outline and advance, not text.

    Allocation follows the caller's stable record/line order. Existing mappings
    are reserved. Exhaustion rejects a new shape but never prevents reuse.
    """
    def __init__(self, target, first=0xE100, last=0xF8FF):
        if not 0xE100 <= first <= last <= 0xF8FF:
            raise ValueError('Invalid cluster pool range')
        self.target, self.first, self.last = target, first, last
        self.next_codepoint = first
        self.entries = {}
        self.occurrences = 0

    def intern(self, glyph, advance, bounds):
        key = (advance, bounds[0], glyph.compile(self.target['glyf']))
        if key in self.entries:
            cp, name = self.entries[key]
            if self.target.getBestCmap().get(cp) != name or self.target['hmtx'][name] != (advance, bounds[0]):
                raise ValueError('Allocated cluster mapping changed')
            if self.target['glyf'][name].compile(self.target['glyf']) != key[2]:
                raise ValueError('Allocated cluster outline changed')
            self.occurrences += 1
            return cp, name
        # A code can be reserved in a Unicode subtable that is not getBestCmap().
        cmap = {cp for table in self.target['cmap'].tables if table.isUnicode()
                for cp in table.cmap}
        cp = self.next_codepoint
        while cp <= self.last:
            name = f'vnShapedCluster{cp:04X}'
            if cp not in cmap and name not in self.target.getGlyphOrder():
                break
            cp += 1
        if cp > self.last:
            raise ValueError('Cluster pool capacity exceeded')
        self.target['glyf'][name] = glyph
        self.target['hmtx'][name] = (advance, bounds[0])
        for table in self.target['cmap'].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[cp] = name
        self.entries[key] = (cp, name)
        self.next_codepoint = cp + 1
        self.occurrences += 1
        return cp, name


def bake_clusters(target, donor, line, first_codepoint, font_size, pool=None, display_scale=1.0):
    """Preserve positioned outlines with cumulative (not per-glyph) rounding.

    One native glyph contains each contiguous HarfBuzz cluster. Horizontal ink
    may overhang its advance: padding each cluster would break Arabic joining.
    Only the whole line receives its measured left-overhang padding.
    """
    if pool is not None and pool.target is not target:
        raise ValueError('Cluster pool belongs to another target font')
    if not math.isfinite(display_scale) or not 0 < display_scale <= 1:
        raise ValueError('Display scale must be finite, positive and at most one')
    scale = target['head'].unitsPerEm / donor['head'].unitsPerEm * display_scale
    shift = -min(0, line['inkBoundsPx'][0]) * target['head'].unitsPerEm / font_size
    glyph_set, order = donor.getGlyphSet(), donor.getGlyphOrder()
    cursor, emitted = 0, 0
    result = []
    for run in line['shaped']['runsInVisualOrder']:
        for cluster, group in groupby(run['glyphs'], key=lambda g: g['sourceClusterUtf16']):
            group = list(group)
            cp = first_codepoint + len(result)
            if pool is None and (not 0xE100 <= cp <= 0xF8FF or cp in target.getBestCmap()):
                raise ValueError('PUA collision or diagnostic capacity exceeded')
            name = f'vnShapedCluster{cp:04X}'
            if pool is None and name in target.getGlyphOrder():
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
            glyph.recalcBounds(target['glyf'])
            bounds = [getattr(glyph, key, 0) for key in ('xMin', 'yMin', 'xMax', 'yMax')]
            if any(not -32768 <= n <= 32767 for n in bounds):
                raise ValueError('Cluster TrueType coordinate overflow')
            if pool is not None:
                cp, name = pool.intern(glyph, advance, bounds)
            else:
                target['glyf'][name] = glyph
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
