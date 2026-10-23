"""Bake two diagnostic bidi-aware lines into the native body font; no game writes."""
import argparse
import json
import math
import struct
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from helltaker_localization import core
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow, layout_block, fit_block, measure
from helltaker_localization.display_shaping import shape_runs
from tools.inventory_unity_assets import ui_text

SAMPLES = {
    'ar': ['العربية ١٢٣ Helltaker 45', 'لَا عَرَبِيّ ٦٧٨ END'],
    'fa': ['می\u200cبینم ۱۲۳ Helltaker 45', 'فارسی ۶۷۸ END'],
    'he': ['שָׁלוֹם 123 Helltaker 45', 'עִבְרִית 678 END'],
    'hi': ['हिन्दी कि क्षि १२३ Helltaker', 'त्रि श्री ४५६ END'],
    'th': ['ภาษาไทย น้ำ กิ่ ๑๒๓ Helltaker', 'ผู้เล่น ๔๕๖ END'],
}


def outlines(font):
    glyphs = font.getGlyphSet()
    result = {}
    for name in font.getGlyphOrder():
        pen = RecordingPen()
        glyphs[name].draw(pen)
        result[name] = pen.value
    return result


def build(locale, output, clusters=False, reuse_clusters=False, fit_long=False, minimum_size=28):
    core.require(locale in SAMPLES, 'Explicit supported shaping probe locale required')
    core.require(not reuse_clusters or clusters, 'Cluster reuse requires cluster baking')
    core.require(not fit_long or clusters, 'Long fitting requires cluster baking')
    core.require(type(minimum_size) is int and 24 <= minimum_size <= 36, 'Diagnostic minimum size must be 24 through 36')
    core.require(fit_long or minimum_size == 28, 'Custom minimum size requires long fitting')
    output = Path(output)
    core.require(not output.exists(), 'Output already exists')
    root = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')
    manifest = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    blobs = {name: (root / name).read_bytes() for name in ['level0', 'sharedassets0.assets']}
    for name, blob in blobs.items():
        core.require(core.sha(blob) == manifest[name]['sha256'], 'Original native source changed')
    scene = next(o.assets_file for o in UnityPy.load(blobs['level0']).objects)
    raw = scene.objects[458].get_raw_data()
    field = ui_text(raw)
    graphic = (32 + struct.unpack_from('<i', raw, 28)[0] + 3) & ~3
    horizontal, vertical, spacing = struct.unpack_from('<iif', raw, graphic + 80)
    rectangle = scene.objects[300].read_typetree()
    core.require(field['font']['pathId'] == 358 and field['fontSize'] == 36 and
                 field['fontStyle'] == 0 and horizontal == vertical == 0 and spacing == 1.0,
                 'Native body layout contract changed')
    width, height = rectangle['m_SizeDelta']['x'], rectangle['m_SizeDelta']['y']
    core.require((width, height) == (960, 120), 'Native body rectangle changed')
    asset = next(o.assets_file for o in UnityPy.load(blobs['sharedassets0.assets']).objects)
    before = {pid: core.sha(obj.get_raw_data()) for pid, obj in asset.objects.items()}
    tree = asset.objects[358].read_typetree()
    target_bytes = bytes(tree['m_FontData'])
    donor_bytes = bytes(asset.objects[359].read_typetree()['m_FontData'])
    if locale in ('he', 'hi', 'th'):
        names = {'he': 'Hebrew', 'hi': 'Devanagari', 'th': 'Thai'}
        vendor = core.PROJECT / 'resources/fonts/vendor/noto-complex'
        name = 'NotoSans' + names[locale] + 'Latin-Regular.ttf'
        provenance = core.read_json(vendor / 'provenance.json')
        donor_bytes = (vendor / name).read_bytes()
        core.require(core.sha(donor_bytes) == provenance['outputs'][name]['sha256'], 'Pinned complex donor changed')
        core.require(clusters, 'New script probes require positioned cluster baking')
    target, donor = TTFont(BytesIO(target_bytes)), TTFont(BytesIO(donor_bytes))
    original_outlines = outlines(target)
    original_metrics = dict(target['hmtx'].metrics)
    original_cmap = dict(target.getBestCmap())
    original_vertical = {name: getattr(target['hhea'], name) for name in ['ascent', 'descent', 'lineGap']}
    records = [{'id': f'local/m1.json:L000{index}', 'text': text}
               for index, text in enumerate(SAMPLES[locale], 2)]
    shaping_size = field['fontSize']
    fitting = None
    if fit_long:
        records[0]['text'] = ' '.join([records[0]['text']] * 3)
        # Budget the actual requested glyphs, not unrelated extrema in the
        # donor's full repertoire. Preserve the original target cell metrics.
        # Line-specific shaping and saved outlines are checked again below.
        shaped_records = [shape_runs(r['text'], donor_bytes, locale) for r in records]
        budgets = []
        unit_scale = target['head'].unitsPerEm / field['fontSize']
        for size in range(36, minimum_size - 1, -1):
            ink = [measure(r, donor_bytes, size)['inkBoundsPx'] for r in shaped_records]
            ascent = max(original_vertical['ascent'], *(math.ceil(b[3] * unit_scale) for b in ink))
            descent = min(original_vertical['descent'], *(math.floor(b[1] * unit_scale) for b in ink))
            line_height = (ascent - descent + original_vertical['lineGap']) / unit_scale * spacing
            budgets.append(LayoutBudget(width, height, line_height, size))
        def validate_raster(layout):
            from helltaker_localization.display_baking import bake_clusters, ClusterPool, raster_width_bound
            temporary = TTFont(BytesIO(target_bytes))
            pool = ClusterPool(temporary)
            for line in layout['lines']:
                parts = bake_clusters(temporary, donor, line, 0xE100, field['fontSize'], pool,
                                      display_scale=layout['budget']['font_size_px'] / field['fontSize'])
                bound = raster_width_bound(parts, temporary['head'].unitsPerEm, field['fontSize'])
                if bound > width:
                    raise LayoutOverflow(f"Native raster advance bound exceeds width: {bound} > {width}")
        fitting = fit_block(records, donor_bytes, locale,
                            budgets, max_lines=2, validate_layout=validate_raster)
        fitting['metricBasis'] = 'Original target cell plus outward-rounded ink of complete requested records; final baked lines revalidated.'
        shaping_size = fitting['budget']['font_size_px']
    # Only width is provisional. Final height is checked after native glyph bounds
    # determine the expanded shared font metrics. Never emit a provisional pack.
    provisional = layout_block(records, donor_bytes, locale, LayoutBudget(width, 20000, 10000, shaping_size))
    core.require(len(provisional['lines']) == 2, 'Diagnostic requires exactly two composed lines')
    donor_set, donor_order = donor.getGlyphSet(), donor.getGlyphOrder()
    scale = target['head'].unitsPerEm / donor['head'].unitsPerEm
    spans = []
    baked = []
    from helltaker_localization.display_baking import ClusterPool
    pool = ClusterPool(target) if reuse_clusters else None
    for index, line in enumerate(provisional['lines']):
        if clusters:
            from helltaker_localization.display_baking import bake_clusters
            parts = bake_clusters(target, donor, line, 0xE100 + len(baked), field['fontSize'], pool=pool,
                                  display_scale=shaping_size / field['fontSize'])
            baked.extend(parts)
            spans.append({'sourceId': line['sourceId'], 'logical': line['logical'],
                          'encoded': ''.join(chr(p['codepoint']) for p in parts), 'clusters': parts})
            continue
        cp = 0xE100 + index
        core.require(cp not in target.getBestCmap(), 'PUA collision')
        name = 'vnBidiLine' + str(index)
        core.require(name not in target.getGlyphOrder(), 'Glyph-name collision')
        pen = TTGlyphPen(None)
        cursor = 0
        # Include overhang in the advance; all runs share one baseline.
        shift = -min(0, line['inkBoundsPx'][0]) * target['head'].unitsPerEm / field['fontSize']
        for run in line['shaped']['runsInVisualOrder']:
            for glyph in run['glyphs']:
                recording = DecomposingRecordingPen(donor_set)
                donor_set[donor_order[glyph['glyphId']]].draw(recording)
                recording.replay(TransformPen(pen, (scale, 0, 0, scale,
                    (cursor + glyph['offset'][0]) * scale + shift, glyph['offset'][1] * scale)))
                cursor += glyph['advance'][0]
        target['glyf'][name] = pen.glyph()
        glyph = target['glyf'][name]
        glyph.recalcBounds(target['glyf'])
        core.require(all(-32768 <= value <= 32767 for value in [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]), 'TrueType coordinate overflow')
        advance = math.ceil(line['widthPx'] * target['head'].unitsPerEm / field['fontSize'])
        core.require(0 < advance <= 65535 and glyph.xMax <= advance + 1, 'Invalid baked line advance')
        target['hmtx'][name] = (advance, glyph.xMin)
        for table in target['cmap'].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[cp] = name
        target['hhea'].ascent = max(target['hhea'].ascent, glyph.yMax)
        target['hhea'].descent = min(target['hhea'].descent, glyph.yMin)
        target['OS/2'].sTypoAscender = max(target['OS/2'].sTypoAscender, glyph.yMax)
        target['OS/2'].sTypoDescender = min(target['OS/2'].sTypoDescender, glyph.yMin)
        target['OS/2'].usWinAscent = max(target['OS/2'].usWinAscent, glyph.yMax)
        target['OS/2'].usWinDescent = max(target['OS/2'].usWinDescent, -glyph.yMin)
        spans.append({'sourceId': line['sourceId'], 'logical': line['logical'], 'codepoint': cp,
                      'glyph': name, 'advance': advance, 'bounds': [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]})
    if clusters:
        for part in baked:
            low, high = part['bounds'][1], part['bounds'][3]
            target['hhea'].ascent = max(target['hhea'].ascent, high)
            target['hhea'].descent = min(target['hhea'].descent, low)
            target['OS/2'].sTypoAscender = max(target['OS/2'].sTypoAscender, high)
            target['OS/2'].sTypoDescender = min(target['OS/2'].sTypoDescender, low)
            target['OS/2'].usWinAscent = max(target['OS/2'].usWinAscent, high)
            target['OS/2'].usWinDescent = max(target['OS/2'].usWinDescent, -low)
        # TrueType outline rounding can shrink extrema by a fraction of a
        # font unit. The cell must also contain the measured, unrounded ink.
        for line in provisional['lines']:
            unit_scale = target['head'].unitsPerEm / field['fontSize']
            low = math.floor(line['inkBoundsPx'][1] * unit_scale)
            high = math.ceil(line['inkBoundsPx'][3] * unit_scale)
            target['hhea'].ascent = max(target['hhea'].ascent, high)
            target['hhea'].descent = min(target['hhea'].descent, low)
            target['OS/2'].sTypoAscender = max(target['OS/2'].sTypoAscender, high)
            target['OS/2'].sTypoDescender = min(target['OS/2'].sTypoDescender, low)
            target['OS/2'].usWinAscent = max(target['OS/2'].usWinAscent, high)
            target['OS/2'].usWinDescent = max(target['OS/2'].usWinDescent, -low)
    native_line_height = (target['hhea'].ascent - target['hhea'].descent + target['hhea'].lineGap) / target['head'].unitsPerEm * field['fontSize'] * spacing
    final_layout = layout_block(records, donor_bytes, locale, LayoutBudget(width, height, native_line_height, shaping_size))
    core.require([line['logical'] for line in final_layout['lines']] == [span['logical'] for span in spans], 'Final metrics changed the provisional line plan')
    if clusters:
        for span in spans:
            cursor = left = right = 0
            for part in span['clusters']:
                left = min(left, cursor + part['bounds'][0])
                right = max(right, cursor + part['bounds'][2])
                cursor += part['advance']
            actual_width = (max(cursor, right) - left) / target['head'].unitsPerEm * field['fontSize']
            core.require(actual_width <= width, 'Rounded baked line exceeds native width')
    family = 'VN Revival Shaped ' + ('Cluster' if clusters else 'Dialogue') + ' Probe ' + locale.upper()
    copyright_text = target['name'].getDebugName(0) + '\n' + donor['name'].getDebugName(0)
    for record in target['name'].names:
        values = {1: family, 4: family, 6: family.replace(' ', ''), 16: family,
                  0: copyright_text}
        if record.nameID in values:
            record.string = values[record.nameID].encode(record.getEncoding())
    if 'DSIG' in target:
        del target['DSIG']
    target['maxp'].recalc(target)
    target['hhea'].recalc(target)
    target.recalcBBoxes = False
    target.recalcTimestamp = False
    buffer = BytesIO()
    target.save(buffer)
    payload = buffer.getvalue()
    reread = TTFont(BytesIO(payload))
    after_outlines = outlines(reread)
    core.require(all(after_outlines[name] == value for name, value in original_outlines.items()), 'Original outline changed')
    core.require(all(reread['hmtx'][name] == value for name, value in original_metrics.items()), 'Original advance changed')
    core.require(all(reread.getBestCmap()[cp] == name for cp, name in original_cmap.items()), 'Original cmap changed')
    for span in (baked if clusters else spans):
        core.require(reread.getBestCmap()[span['codepoint']] == span['glyph'] and reread['hmtx'][span['glyph']][0] == span['advance'], 'Baked line read-back mismatch')
        glyph = reread['glyf'][span['glyph']]
        if glyph.numberOfContours == 0:
            continue
        core.require(reread['head'].xMin <= glyph.xMin <= glyph.xMax <= reread['head'].xMax and
                     reread['head'].yMin <= glyph.yMin <= glyph.yMax <= reread['head'].yMax and
                     reread['hhea'].advanceWidthMax >= span['advance'], 'Font-level bounds do not contain baked line')
    native_metrics_before = {key: tree[key] for key in ('m_FontSize', 'm_Ascent', 'm_Descent', 'm_LineSpacing')}
    if clusters:
        metric_scale = tree['m_FontSize'] / reread['head'].unitsPerEm
        core.require(metric_scale > 0, 'Invalid native font metric scale')
        tree['m_Ascent'] = reread['hhea'].ascent * metric_scale
        tree['m_Descent'] = reread['hhea'].descent * metric_scale
        tree['m_LineSpacing'] = (reread['hhea'].ascent - reread['hhea'].descent + reread['hhea'].lineGap) * metric_scale
    tree['m_FontData'], tree['m_Name'], tree['m_FontNames'] = list(payload), family.replace(' ', ''), [family]
    asset.objects[358].save_typetree(tree)
    rebuilt = asset.save()
    after = next(o.assets_file for o in UnityPy.load(rebuilt).objects)
    core.require(set(after.objects) == set(before), 'Native inventory changed')
    core.require([pid for pid, obj in after.objects.items() if core.sha(obj.get_raw_data()) != before[pid]] == [358], 'Unexpected native object mutation')
    source = core.validate_source(core.read_json(core.SOURCE))
    authored = {'locale': locale, 'sourceFingerprint': source['fingerprint'],
                'translations': {span['sourceId']: {'sourceSha256': source['records'][span['sourceId']]['sourceSha256'], 'text': span['encoded'] if clusters else chr(span['codepoint'])} for span in spans}}
    output.mkdir(parents=True)
    core.build_pack(source, locale, output / 'pack', authored, 'probe')
    core.verify_pack(output / 'pack')
    (output / 'sharedassets0.assets').write_bytes(rebuilt)
    (output / 'probe-font.ttf').write_bytes(payload)
    report = {'status': 'static-native-line-probe-passed; actual renderer pending', 'locale': locale,
              'asset': 'sharedassets0.assets', 'bakingMode': 'clusters' if clusters else 'whole-line',
              'clusterReuse': {'enabled': reuse_clusters, 'occurrences': len(baked),
                               'uniqueGlyphs': len({p['codepoint'] for p in baked})},
              'sourceSha256': core.sha(blobs['sharedassets0.assets']), 'patchSha256': core.sha(rebuilt),
              'fontSha256': core.sha(payload), 'donorSha256': core.sha(donor_bytes), 'spans': spans,
              'nativeField': field, 'rectangle': rectangle, 'sceneSha256': core.sha(blobs['level0']),
              'sourceTextObjectSha256': core.sha(raw), 'originalHhea': original_vertical,
              'expandedHhea': {name: getattr(reread['hhea'], name) for name in original_vertical},
              'nativeLineHeightHypothesis': native_line_height, 'layout': final_layout,
              'fitting': fitting, 'displayScale': shaping_size / field['fontSize'],
              'effectiveShapingSize': shaping_size,
              'nativeFontMetricsBefore': native_metrics_before,
              'nativeFontMetricsAfter': {key: after.objects[358].read_typetree()[key] for key in native_metrics_before},
              'changedObjects': [358], 'verifiedNativeObjects': len(before),
              'recipes': {p: core.sha((core.PROJECT / p).read_bytes()) for p in ['tools/build_shaped_dialogue_probe.py', 'helltaker_localization/display_shaping.py', 'helltaker_localization/display_layout.py', 'helltaker_localization/display_baking.py']},
              'limits': ['Two synthetic lines only; no new translation or texture changes.',
                         'Hhea-derived line height is a runtime hypothesis, not yet established Unity behavior.',
                         'Baked Latin uses the selected diagnostic donor style; original mapped Latin glyphs remain unchanged. Final style selection pending.',
                         'Header font and scene fields unchanged; original installation untouched.']}
    (output / 'patch.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return {'locale': locale, 'lineHeight': native_line_height, 'output': str(output)}


def opening_from_dialogue(locale, base, output, line_index=0):
    """Exercise one baked line without needing an opening Return action."""
    core.require(locale in SAMPLES, 'Explicit supported shaping probe locale required')
    base, output = Path(base), Path(output)
    core.require(not output.exists(), 'Output already exists')
    report = core.read_json(base / 'patch.json')
    core.require(report['locale'] == locale and report['asset'] == 'sharedassets0.assets', 'Wrong base diagnostic')
    core.require(line_index in (0, 1), 'Explicit diagnostic line index required')
    selected = report['spans'][line_index]
    payload = (base / report['asset']).read_bytes()
    core.require(core.sha(payload) == report['patchSha256'], 'Base font changed')
    source = core.validate_source(core.read_json(core.SOURCE))
    key = 'local/m1.json:L0020'
    authored = {'locale': locale, 'sourceFingerprint': source['fingerprint'], 'translations': {
        key: {'sourceSha256': source['records'][key]['sourceSha256'], 'text': selected.get('encoded') or chr(selected['codepoint'])}}}
    output.mkdir(parents=True)
    core.build_pack(source, locale, output / 'pack', authored, 'probe')
    core.verify_pack(output / 'pack')
    (output / report['asset']).write_bytes(payload)
    report['originalDialogueReportSha256'] = core.sha((base / 'patch.json').read_bytes())
    report['probeMode'] = f'opening-baked-line-{line_index}-only; original English continuation prompt retained'
    report['runtimeBindings'] = {key: selected}
    report['openingRecipeSha256'] = core.sha(Path(__file__).read_bytes())
    report['limits'].append('Opening capture only; dialogue continuation is untested by this route.')
    (output / 'patch.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return {'locale': locale, 'output': str(output), 'mode': report['probeMode']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', choices=sorted(SAMPLES), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--opening-from', type=Path, help='Reuse this exact dialogue font for a capture-only opening probe')
    parser.add_argument('--clusters', action='store_true', help='Bake positioned clusters instead of whole-line glyphs')
    parser.add_argument('--reuse-clusters', action='store_true', help='Reuse exact serialized cluster outlines and metrics')
    parser.add_argument('--fit-long', action='store_true', help='Fit three repetitions of the first sample plus its complete tail')
    parser.add_argument('--minimum-size', type=int, choices=range(24, 37), default=28,
                        help='Explicit diagnostic floor for --fit-long; not a final readability policy')
    parser.add_argument('--opening-line', type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    if args.opening_from and (args.fit_long or args.minimum_size != 28):
        parser.error('Fitting options cannot be mixed with --opening-from')
    result = opening_from_dialogue(args.locale, args.opening_from, args.output, args.opening_line) if args.opening_from else build(args.locale, args.output, args.clusters, args.reuse_clusters, args.fit_long, args.minimum_size)
    print(json.dumps(result))
