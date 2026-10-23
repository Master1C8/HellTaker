#!/usr/bin/env python3
"""Extend the two text fonts with missing Cyrillic outlines; never write game files.

This resource candidate is bound to the Russian draft corpus. It preserves
existing outlines, advances, space and vertical metrics. In-game role/layout
acceptance remains separate from static coverage.
"""
from pathlib import Path
from io import BytesIO
import argparse
import hashlib
import json
import shutil
import sys
import UnityPy
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core

sha = lambda data: hashlib.sha256(data).hexdigest()


def outlines(font):
    glyphs = font.getGlyphSet()
    result = {}
    for name in font.getGlyphOrder():
        pen = RecordingPen()
        glyphs[name].draw(pen)
        result[name] = pen.value
    return result


def extend(original, donor_bytes, required, family, *, allowed_ranges=((0x400, 0x52F),), glyph_prefix='vnCyrl', allow_static_donor=False, cubic_error=None):
    font = TTFont(BytesIO(original))
    original_outlines = outlines(font)
    original_metrics = dict(font['hmtx'].metrics)
    cmap = dict(font.getBestCmap())
    weight = font['OS/2'].usWeightClass
    donor = TTFont(BytesIO(donor_bytes))
    if 'fvar' in donor:
        donor = instantiateVariableFont(donor, {'wght': weight, 'wdth': 100}, inplace=True)
    elif not allow_static_donor:
        raise ValueError('Static donor requires explicit approval in the recipe')
    if 'CFF ' in donor and (cubic_error is None or not 0 < cubic_error <= 1):
        raise ValueError('CFF donor requires explicit conversion error of at most one target font unit')
    donor_cmap = donor.getBestCmap()
    glyphs = donor.getGlyphSet()
    scale = font['OS/2'].sCapHeight / donor['OS/2'].sCapHeight
    added = []
    for cp in sorted(required - set(cmap)):
        if not any(start <= cp <= end for start, end in allowed_ranges):
            raise ValueError('Missing character outside the declared extension ranges: U+%04X' % cp)
        if cp not in donor_cmap:
            raise ValueError('Donor is missing U+%04X' % cp)
        donor_name = donor_cmap[cp]
        name = glyph_prefix + '%04X' % cp
        if name in font.getGlyphOrder():
            raise ValueError('Glyph name collision')
        recording = DecomposingRecordingPen(glyphs)
        glyphs[donor_name].draw(recording)
        pen = TTGlyphPen(None)
        converted_pen = Cu2QuPen(pen, max_err=cubic_error, reverse_direction=True) if 'CFF ' in donor else pen
        recording.replay(TransformPen(converted_pen, (scale, 0, 0, scale, 0, 0)))
        glyph = pen.glyph()
        font['glyf'][name] = glyph
        glyph.recalcBounds(font['glyf'])
        if glyph.yMax > font['OS/2'].usWinAscent or glyph.yMin < -font['OS/2'].usWinDescent:
            raise ValueError('Glyph exceeds preserved vertical bounds: U+%04X' % cp)
        width = round(donor['hmtx'][donor_name][0] * scale)
        font['hmtx'][name] = (width, glyph.xMin)
        for table in font['cmap'].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[cp] = name
        added.append({'codepoint': cp, 'glyph': name, 'advance': width,
                      'bounds': [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]})
    copyright_text = font['name'].getDebugName(0) + '\n' + donor['name'].getDebugName(0)
    replacements = {0: copyright_text, 1: family, 2: 'Regular', 4: family,
                    6: family.replace(' ', ''), 16: family, 17: 'Regular',
                    3: family.replace(' ', '') + '-glyph-extension-1'}
    for record in font['name'].names:
        if record.nameID in replacements:
            record.string = replacements[record.nameID].encode(record.getEncoding())
    if 'DSIG' in font:
        del font['DSIG']
    # Amiri's existing uni06F6 stored xMin differs from its contour bound.
    # Recalculating it shifts FreeType's lsb-based outline placement. New glyph
    # bounds were calculated above; retain existing glyph/table bounds verbatim.
    font['maxp'].recalc(font)
    font['hhea'].recalc(font)
    font.recalcBBoxes = False
    font.recalcTimestamp = False
    buffer = BytesIO()
    font.save(buffer)
    payload = buffer.getvalue()
    checked = TTFont(BytesIO(payload))
    checked_outlines = outlines(checked)
    differences = [g for g, value in original_outlines.items() if checked_outlines[g] != value]
    if differences:
        first = differences[0]
        raise ValueError('Existing outlines changed: ' + repr((differences[:5], first, original_outlines[first][:4], checked_outlines[first][:4])))
    assert all(checked['hmtx'][g] == value for g, value in original_metrics.items())
    assert all(checked.getBestCmap()[cp] == name for cp, name in cmap.items())
    assert required <= set(checked.getBestCmap())
    assert checked['hmtx'][checked.getBestCmap()[0x20]][0] > 0
    return payload, {'family': family, 'weight': weight, 'donorScale': scale,
                     'sourceSha256': sha(original), 'fontSha256': sha(payload),
                     'added': added, 'existingOutlinesAndMetrics': 'exactly preserved',
                     'copyright': copyright_text, 'donorKerning': 'not imported',
                     'donorWeight': donor['OS/2'].usWeightClass,
                     'curveConversion': {'kind': 'cubic-to-quadratic', 'maxErrorTargetUnits': cubic_error,
                                         'reverseDirection': True} if 'CFF ' in donor else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--probe-pack', type=Path, required=True)
    parser.add_argument('--corpus', type=Path,
                        default=core.PROJECT / 'translations/ru/translation.json')
    parser.add_argument('--dialogue-only', action='store_true',
                        help='Bind the dialogue-scoped draft and change only its shared font 358')
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Choose a new output directory')
    core.verify_pack(args.probe_pack)
    vendor = core.PROJECT / 'resources/fonts/vendor/noto-serif'
    provenance = core.read_json(vendor / 'provenance.json')
    donor_bytes = (vendor / 'NotoSerif-variable.ttf').read_bytes()
    assert sha(donor_bytes) == provenance['files']['NotoSerif-variable.ttf']['sha256']
    corpus_path = args.corpus
    glossary_path = core.PROJECT / 'data/games/helltaker/locales/ru.json'
    corpus = core.read_json(corpus_path)
    core.require(corpus['locale'] == 'ru', 'This recipe requires the Russian corpus')
    pack = core.read_json(args.probe_pack / 'pack.json')
    core.require(pack['locale'] == 'ru' and pack['sourceFingerprint'] == corpus['sourceFingerprint'],
                 'Pack and corpus bindings differ')
    if args.dialogue_only:
        from tools.build_dialogue_scope import load_scope, scope_translation
        source, scope = load_scope()
        core.require(corpus == scope_translation(source, scope, corpus), 'Expected dialogue-scoped draft')
        for name in source['files']:
            rows = core.split_table((args.probe_pack / 'files' / name).read_bytes())
            for number, (value, ending) in enumerate(rows, 1):
                key = f'{name}:L{number:04d}'
                record = source['records'][key]
                expected_value = corpus['translations'][key]['text'] if key in scope['included'] else record['text']
                core.require(value == expected_value and ending == record['ending'], 'Pack/corpus row mismatch: ' + key)
    text = ''.join(row['text'] for row in corpus['translations'].values())
    if not args.dialogue_only:
        text += glossary_path.read_text()  # Historical broad candidate also covers glossary prose.
    required = {ord(c) for c in text if not c.isspace()}
    required |= set(range(0x410, 0x450)) | {0x401, 0x451, 0x20}
    source_path = core.PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets'
    original = source_path.read_bytes()
    expected = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')[source_path.name]['sha256']
    assert sha(original) == expected
    env = UnityPy.load(original)
    asset = next(o.assets_file for o in env.objects)
    before = {k: sha(o.get_raw_data()) for k, o in asset.objects.items()}
    fonts = []
    prepared = {}
    assignments = [(358, 'VN Revival Serif RU')]
    if not args.dialogue_only:
        assignments.append((359, 'VN Revival Display RU'))
    for path_id, family in assignments:
        obj = asset.objects[path_id]
        tree = obj.read_typetree()
        payload, report = extend(bytes(tree['m_FontData']), donor_bytes, required, family)
        report['pathId'] = path_id
        fonts.append(report)
        prepared[family.replace(' ', '') + '.ttf'] = payload
        tree['m_FontData'] = list(payload)
        tree['m_FontNames'] = [family]
        tree['m_Name'] = family.replace(' ', '')
        obj.save_typetree(tree)
    rebuilt = asset.save()
    reread = UnityPy.load(rebuilt)
    after = next(o.assets_file for o in reread.objects)
    assert set(after.objects) == set(before)
    changed = [k for k, o in after.objects.items() if sha(o.get_raw_data()) != before[k]]
    assert changed == [pid for pid, _ in assignments], changed
    for report in fonts:
        assert sha(bytes(after.objects[report['pathId']].read_typetree()['m_FontData'])) == report['fontSha256']
    args.output.mkdir(parents=True)
    shutil.copytree(args.probe_pack, args.output / 'pack')
    (args.output / source_path.name).write_bytes(rebuilt)
    for name, data in prepared.items():
        (args.output / name).write_bytes(data)
    report = {'status': 'static coverage passed; runtime role acceptance pending',
              'asset': source_path.name, 'sourceSha256': sha(original), 'patchSha256': sha(rebuilt),
              'corpusSha256': sha(corpus_path.read_bytes()), 'glossarySha256': sha(glossary_path.read_bytes()),
              'requiredCharacters': ''.join(chr(cp) for cp in sorted(required)),
              'fonts': fonts, 'changedObjects': changed, 'donorProvenance': provenance,
              'builderSha256': sha(Path(__file__).read_bytes()),
              'limits': ['Embedded text inventory remains incomplete', 'No native role/layout acceptance',
                         'Segment7 numeric display is unchanged', 'No imported Cyrillic kerning']}
    if args.dialogue_only:
        report.update(scope='Complete Russian dialogue draft; original menus, settings and textures retained',
                      packFingerprint=pack['fingerprint'],
                      dialogueScopeSha256=sha((core.PROJECT / 'resources/dialogue-scope.json').read_bytes()),
                      limits=['Full-corpus native layout and progression acceptance pending',
                              'No imported Cyrillic kerning; original outlines, advances and vertical metrics preserved',
                              'Only shared dialogue font 358 changed; all other native objects are byte-identical'])
    (args.output / 'patch.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'output': str(args.output), 'changedObjects': changed,
                      'addedGlyphs': {f['family']: len(f['added']) for f in fonts}}))


if __name__ == '__main__':
    main()
