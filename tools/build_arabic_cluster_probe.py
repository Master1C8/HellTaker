#!/usr/bin/env python3
"""Bake one diagnostic Arabic sample into added glyphs; no game writes.

Preserve Crimson Pro's existing glyphs and horizontal metrics. Add HarfBuzz-shaped Amiri
word outlines at the same baseline, with positioned marks inside each glyph.
This is a feasibility sample, not a general locale compiler or release font.
"""
from pathlib import Path
from io import BytesIO
import argparse
import hashlib
import json
import re
import sys
import importlib.metadata
import UnityPy
import uharfbuzz as hb
from bidi import algorithm as bidi
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core

sha = lambda data: hashlib.sha256(data).hexdigest()


def visual_order(text, spans):
    storage = bidi.get_empty_storage()
    storage['base_level'] = 1
    storage['base_dir'] = 'R'
    bidi.get_embedding_levels(text, storage, False, False)
    for index, character in enumerate(storage['chars']):
        character['source_index'] = index
    for operation in [bidi.explicit_embed_and_overrides, bidi.resolve_weak_types,
                      bidi.resolve_neutral_types, bidi.resolve_implicit_levels,
                      bidi.reorder_resolved_levels, bidi.apply_mirroring]:
        operation(storage, False)
    result = []
    seen = set()
    for character in storage['chars']:
        index = character['source_index']
        span = next((s for s in spans if s['start'] <= index < s['end']), None)
        if span is None:
            result.append(character['ch'])
        elif span['start'] not in seen:
            result.append(chr(span['codepoint']))
            seen.add(span['start'])
    if len(seen) != len(spans):
        raise ValueError('Bidi mapping lost a shaped span')
    return ''.join(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise ValueError('Choose a new output directory')
    source_path = core.PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets'
    original = source_path.read_bytes()
    baseline = json.loads((core.PROJECT / 'evidence/unity-discovery-v2/noop-roundtrip.json').read_text())
    expected = next(row['sourceSha256'] for row in baseline['files'] if Path(row['asset']).name == source_path.name)
    if sha(original) != expected:
        raise ValueError('Preview font asset differs from verified baseline')
    env = UnityPy.load(original)
    asset = next(o.assets_file for o in env.objects)
    before = {k: sha(o.get_raw_data()) for k, o in asset.objects.items()}
    target_object = asset.objects[358]
    target_tree = target_object.read_typetree()
    donor_tree = asset.objects[359].read_typetree()
    target_bytes = bytes(target_tree['m_FontData'])
    donor_bytes = bytes(donor_tree['m_FontData'])
    target = TTFont(BytesIO(target_bytes))
    donor = TTFont(BytesIO(donor_bytes))
    donor_set = donor.getGlyphSet()
    donor_order = donor.getGlyphOrder()
    hb_font = hb.Font(hb.Face(donor_bytes))
    hb_font.scale = (donor['head'].unitsPerEm, donor['head'].unitsPerEm)
    scale = target['head'].unitsPerEm / donor['head'].unitsPerEm
    original_vertical = {table: {field: getattr(target[table], field) for field in fields}
                         for table, fields in {'hhea': ['ascent', 'descent'],
                             'OS/2': ['sTypoAscender', 'sTypoDescender', 'usWinAscent', 'usWinDescent']}.items()}
    logical = 'العربية لا لَا عَرَبِيّ — Helltaker'
    spans = []
    for index, match in enumerate(re.finditer(r'[\u0600-\u06ff]+', logical)):
        word = match.group()
        codepoint = 0xE000 + index
        if codepoint in target.getBestCmap():
            raise ValueError('PUA collision')
        buffer = hb.Buffer()
        buffer.add_str(word)
        buffer.guess_segment_properties()
        buffer.language = 'ar'
        hb.shape(hb_font, buffer)
        pen = TTGlyphPen(None)
        cursor_x = cursor_y = 0
        positions = []
        for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
            if info.codepoint == 0:
                raise ValueError('Missing donor glyph')
            glyph_name = donor_order[info.codepoint]
            recording = DecomposingRecordingPen(donor_set)
            donor_set[glyph_name].draw(recording)
            recording.replay(TransformPen(pen, (scale, 0, 0, scale,
                (cursor_x + position.x_offset) * scale,
                (cursor_y + position.y_offset) * scale)))
            positions.append({'glyph': glyph_name, 'cluster': info.cluster,
                              'advance': position.x_advance,
                              'offset': [position.x_offset, position.y_offset]})
            cursor_x += position.x_advance
            cursor_y += position.y_advance
        name = 'vnArabicProbe' + str(index)
        glyph = pen.glyph()
        target['glyf'][name] = glyph
        glyph.recalcBounds(target['glyf'])
        # Keep a shared baseline. Expand vertical bounds instead of clipping or
        # shrinking complex-script marks; resulting line layout needs runtime QA.
        target['hhea'].ascent = max(target['hhea'].ascent, glyph.yMax)
        target['hhea'].descent = min(target['hhea'].descent, glyph.yMin)
        target['OS/2'].sTypoAscender = max(target['OS/2'].sTypoAscender, glyph.yMax)
        target['OS/2'].sTypoDescender = min(target['OS/2'].sTypoDescender, glyph.yMin)
        target['OS/2'].usWinAscent = max(target['OS/2'].usWinAscent, glyph.yMax)
        target['OS/2'].usWinDescent = max(target['OS/2'].usWinDescent, -glyph.yMin)
        target['hmtx'][name] = (round(cursor_x * scale), glyph.xMin)
        for cmap in target['cmap'].tables:
            if cmap.isUnicode() and cmap.format in (4, 12):
                cmap.cmap[codepoint] = name
        spans.append({'start': match.start(), 'end': match.end(), 'text': word,
                      'codepoint': codepoint, 'glyph': name,
                      'advance': round(cursor_x * scale), 'positions': positions,
                      'bounds': [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]})
    family = 'VN Revival Helltaker Arabic Probe'
    names = {1: family, 2: 'Regular', 4: family, 6: 'VNRevivalHelltakerArabicProbe',
             16: family, 17: 'Regular',
             0: target['name'].getDebugName(0) + '\n' + donor['name'].getDebugName(0)}
    for record in target['name'].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    if 'DSIG' in target:
        del target['DSIG']
    font_buffer = BytesIO()
    target.save(font_buffer)
    font_bytes = font_buffer.getvalue()
    reread = TTFont(BytesIO(font_bytes))
    for span in spans:
        assert reread.getBestCmap()[span['codepoint']] == span['glyph']
        assert reread['hmtx'][span['glyph']][0] == span['advance']
    original_font = TTFont(BytesIO(target_bytes))
    assert all(reread['hmtx'][g] == original_font['hmtx'][g] for g in original_font.getGlyphOrder())
    target_tree['m_FontData'] = list(font_bytes)
    target_tree['m_Name'] = 'VNRevivalHelltakerArabicProbe'
    target_tree['m_FontNames'] = [family]
    target_object.save_typetree(target_tree)
    rebuilt = asset.save()
    rebuilt_env = UnityPy.load(rebuilt)
    after = next(o.assets_file for o in rebuilt_env.objects)
    changed = [k for k, o in after.objects.items() if before[k] != sha(o.get_raw_data())]
    assert changed == [358], changed
    assert bytes(after.objects[358].read_typetree()['m_FontData']) == font_bytes
    payload = visual_order(logical, spans)
    source = core.validate_source(core.read_json(core.SOURCE))
    key = 'local/m1.json:L0020'
    authored = {'locale': 'ar', 'sourceFingerprint': source['fingerprint'],
                'translations': {key: {'sourceSha256': source['records'][key]['sourceSha256'], 'text': payload}}}
    core.build_pack(source, 'ar', output / 'pack', authored, 'probe')
    core.verify_pack(output / 'pack')
    (output / source_path.name).write_bytes(rebuilt)
    (output / 'probe-font.ttf').write_bytes(font_bytes)
    report = {'status': 'diagnostic-only; runtime review pending', 'logical': logical,
              'visualPayload': payload, 'spans': spans, 'asset': source_path.name,
              'sourceSha256': sha(original), 'patchSha256': sha(rebuilt),
              'fontSha256': sha(font_bytes), 'donorSha256': sha(donor_bytes), 'donorEmScale': 1.0,
              'originalVerticalMetrics': original_vertical,
              'expandedVerticalMetrics': {table: {field: getattr(target[table], field) for field in fields} for table, fields in original_vertical.items()},
              'targetOriginalSha256': sha(target_bytes), 'changedObjects': changed,
              'fontProvenance': 'Embedded Crimson Pro and Amiri; both name-table licenses state SIL OFL 1.1. Renamed local derivative; release license packaging pending.',
              'versions': {n: importlib.metadata.version(n) for n in ['UnityPy', 'fonttools', 'uharfbuzz', 'python-bidi']},
              'limitations': ['Single-line synthetic sample', 'No automatic wrap or rich-text handling', 'No release acceptance'],
              'builderSha256': sha(Path(__file__).read_bytes())}
    (output / 'patch.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'output': str(output), 'changedObjects': changed, 'words': len(spans), 'status': report['status']}))


if __name__ == '__main__':
    main()
