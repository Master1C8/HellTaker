"""Plan the full visible corpus with hash-bound full-role font extensions.

Only the established 960x120 dialogue body has a verified planning budget. Other
roles are measured, not declared to fit overflowing UI or 3D screen rectangles.
"""
import argparse
import platform
from io import BytesIO
from fontTools.ttLib import TTFont
from pathlib import Path

import UnityPy
import uharfbuzz as hb

from helltaker_localization import core
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow, fit_block, measure
from helltaker_localization.display_shaping import shape_runs


def plan(locale, data_root, coverage_path, font_extension_path):
    coverage = core.read_json(coverage_path)
    core.require(locale in coverage['locales'], 'Explicit inventoried locale required')
    locale_coverage = coverage['locales'][locale]
    extension = core.read_json(font_extension_path)
    core.require(extension['locale'] == locale and extension['sourceFingerprint'] == coverage['sourceFingerprint'],
                 'Font extension locale/source differs')
    for name, digest in extension['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Font extension input differs: ' + name)
    for name, digest in extension['files'].items():
        core.require(core.sha((font_extension_path.parent / name).read_bytes()) == digest,
                     'Font extension payload differs: ' + name)
    core.require(set(extension['fonts']) == set(locale_coverage['fonts']), 'Font role set differs')
    for font_id, row in locale_coverage['fonts'].items():
        core.require(extension['fonts'][font_id]['requiredCodepoints'] == row['requiredCodepoints'],
                     'Font role requirements differ')
    own_inputs = {f'translations/{locale}/translation.json',
                  f'translations/{locale}/initial-translation.json',
                  f'data/games/helltaker/locales/{locale}.json'}
    for name, digest in coverage['inputs'].items():
        if (name.startswith('translations/') or name.startswith('data/games/helltaker/locales/')) and name not in own_inputs:
            continue
        core.require(core.sha(core.checked_path(core.PROJECT, name).read_bytes()) == digest,
                     'Font inventory input changed: ' + name)
    source = core.validate_source(core.read_json(core.SOURCE))
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    initial_path = core.PROJECT / f'translations/{locale}/initial-translation.json'
    glossary_path = core.PROJECT / f'data/games/helltaker/locales/{locale}.json'
    target, initial = core.read_json(target_path), core.read_json(initial_path)
    core.require(target['locale'] == initial['locale'] == locale, 'Target locale differs')
    binding_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    layout_path = core.PROJECT / 'evidence/native-layout-inventory-01.json'
    manifest_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    bindings, native = core.read_json(binding_path), core.read_json(manifest_path)
    rows = {r['id']: r for r in core.read_json(layout_path)['rows']}
    assets, fonts = {}, {}
    for font_id, report in coverage['originalFonts'].items():
        name, pid = font_id.split(':')
        if name not in assets:
            raw = (data_root / name).read_bytes()
            core.require(core.sha(raw) == native[name]['sha256'], 'Original font asset changed')
            assets[name] = {o.path_id: o for o in UnityPy.load(raw).objects}
        data = bytes(assets[name][int(pid)].read_typetree()['m_FontData'])
        core.require(core.sha(data) == report['fontSha256'], 'Original font face changed')
        if font_id.startswith('sharedassets0.assets:'):
            data = (font_extension_path.parent / f'font-{pid}.ttf').read_bytes()
            core.require(core.sha(data) == extension['fonts'][font_id]['fontSha256'], 'Extended face differs')
        face = TTFont(BytesIO(data))
        core.require(set(locale_coverage['fonts'][font_id]['requiredCodepoints']) <= set(face.getBestCmap()),
                     'Extended font role cmap incomplete')
        face.close()
        fonts[font_id] = data
    values = {k: r['text'] for k, r in target['translations'].items()}
    core.require(len(values) == 565, 'Incomplete external corpus')
    layouts, overflow, preserved, controls = {}, {}, {}, []
    original_missing = {r['origin'] for r in bindings['originalMissingSourceReferences']}
    for block in bindings['dialogueBlocks']:
        ids, node = block['sourceIdsInOrder'], block['id']
        if not ids:
            controls.append(node)
            continue
        if None in ids:
            core.require(node in original_missing and all(k is None for k in ids),
                         'Unknown/mixed missing source reference: ' + node)
            preserved[node] = 'Original missing source reference; node remains unchanged.'
            continue
        core.require(all(k in source['records'] for k in ids), 'Unknown body source identity')
        if not any(k in values for k in ids):
            preserved[node] = 'Protected-only original node; remains unchanged.'
            continue
        row = rows[block['renderer']]
        core.require(row['font'] == 'sharedassets0.assets:358' and
                     row['fontData']['fontSize'] == 36 and
                     row['serializedLocalSize'] == {'x': 960.0, 'y': 120.0},
                     'Changed established dialogue-body contract: ' + node)
        records = [{'id': k, 'text': values.get(k, source['records'][k]['text'])} for k in ids]
        try:
            result = fit_block(records, fonts[row['font']], locale,
                               [LayoutBudget(960, 120, 60, n) for n in (36, 34, 32, 30, 28)],
                               max_lines=2)
            core.require(result['records'] == records, 'Planner changed source records')
            # Original-font reinsertion uses logical lines, not a baked glyph
            # carrier. Retain the measured result and exact shaping digest without
            # duplicating tens of thousands of reproducible glyph records.
            for line in result['lines']:
                if 'shaped' in line:
                    line['shapingSha256'] = core.fingerprint(line.pop('shaped'))
            result.update(renderer=block['renderer'], bodyStyleOverride=block['bodyStyleOverride'])
            layouts[node] = result
        except LayoutOverflow as error:
            overflow[node] = {'sourceIds': ids, 'reason': str(error)}
    other = []

    def measured(key, text, renderer, role):
        row = rows[renderer]
        contract = coverage['rendererContracts'][renderer]
        shaped = shape_runs(text, fonts[row['font']], locale)
        metrics = measure(shaped, fonts[row['font']], contract['size'])
        other.append({'sourceId': key, 'renderer': renderer, 'font': row['font'],
                      'role': role, 'contract': contract, 'metrics': metrics,
                      'status': 'base-face measurement only; native bold/visible budget/3D scale acceptance pending'})

    for key, entry in bindings['external'].items():
        for consumer in entry['runtimeBindings']:
            if consumer['role'] != 'dialogue-body':
                measured(key, values[key], consumer['renderer'], consumer['role'])
    for key, text in initial['values'].items():
        renderer, field = key.rsplit(':', 1)
        core.require(field == 'm_Text', 'Unknown initial field')
        measured(key, text, renderer, 'initial-text')
    core.require(len(initial['values']) == 735, 'Incomplete initial corpus')
    return {
        'locale': locale, 'status': 'full-text static extended-font planning; not native acceptance',
        'sourceFingerprint': source['fingerprint'],
        'runtimeVersions': {'python': platform.python_version(),
                            'uharfbuzz': hb.__version__, 'harfbuzz': hb.version_string()},
        'inputs': {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in
                   [font_extension_path, *(font_extension_path.parent / name for name in extension['files']),
                    target_path, initial_path, glossary_path, coverage_path, binding_path, layout_path, manifest_path,
                    core.SOURCE, Path(__file__).resolve(),
                    core.PROJECT / 'helltaker_localization/display_layout.py',
                    core.PROJECT / 'helltaker_localization/display_shaping.py',
                    core.PROJECT / 'requirements-native.lock']},
        'fonts': extension['fonts'],
        'fontExtension': str(font_extension_path.relative_to(core.PROJECT)),
        'counts': {'externalRecords': 565, 'initialDisplay': 404, 'initialPreserved': 331,
                   'bodyBlocks': len(layouts) + len(overflow), 'planned': len(layouts),
                   'overflow': len(overflow), 'measuredOtherConsumers': len(other),
                   'controlOnlyNodes': len(controls), 'preservedNodes': len(preserved)},
        'layouts': layouts, 'overflow': overflow, 'otherConsumers': other,
        'controlOnlyNodes': controls, 'preservedNodes': preserved,
        'unboundExternal': locale_coverage['unboundExternal'],
        'limits': ['No wording shortened, omitted or changed; source row and paragraph order retained.',
                   'Body sizes 36/34/32/30/28 are existing planning candidates, not new readability approval.',
                   'HarfBuzz outlines are not Unity text generation; synthetic bold remains unmodeled.',
                   'Other roles have measurements only, no fit claim from overflowing rectangles or 3D world space.',
                   'No installed resources changed; composition, native checks and independent editorial review pending.'],
        'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', required=True, choices=[c for c in core.LOCALES if c != 'en'])
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--coverage', type=Path, required=True)
    parser.add_argument('--font-extension', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    core.require(not args.output.exists(), 'Choose a new immutable output')
    report = plan(args.locale, args.data_root, args.coverage.resolve(), args.font_extension.resolve())
    core.atomic_write(args.output, core.json_bytes(report))
    print(dict(locale=args.locale, **report['counts']))
