"""Audit every authored text occurrence against its original bound font, read-only.

This is a cmap/space preflight, not proof of glyph shape, shaping, fitting or
native rendering. Unbound source text is reported explicitly, never discarded.
"""
import argparse
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path

import UnityPy
from fontTools.ttLib import TTFont

from helltaker_localization import core
from tools.classify_initial_text import validate_preserved


def audit(data_root):
    source_path = core.PROJECT / 'resources/source.json'
    initial_path = core.PROJECT / 'resources/initial-text-classification.json'
    layout_path = core.PROJECT / 'evidence/native-layout-inventory-01.json'
    binding_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    native_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    source = core.validate_source(core.read_json(source_path))
    initial = core.read_json(initial_path)
    layout_rows = core.read_json(layout_path)['rows']
    layouts = {r['id']: r for r in layout_rows}
    core.require(len(layouts) == len(layout_rows) == 735, 'Native layout identities differ')
    bindings = core.read_json(binding_path)['external']
    native = core.read_json(native_path)
    external = {k: r for k, r in source['records'].items() if r['role'] == 'visible-text'}
    core.require(set(external) == set(bindings) and len(external) == 565,
                 'External consumer inventory differs')
    font_ids = sorted({r['font'] for r in layout_rows})
    assets, fonts, font_reports = {}, {}, {}
    for font_id in font_ids:
        name, pid = font_id.split(':')
        if name not in assets:
            raw = (data_root / name).read_bytes()
            core.require(core.sha(raw) == native[name]['sha256'], 'Original native asset differs: ' + name)
            objects = list(UnityPy.load(raw).objects)
            assets[name] = {o.path_id: o for o in objects}
        tree = assets[name][int(pid)].read_typetree()
        raw = bytes(tree['m_FontData'])
        font = TTFont(BytesIO(raw))
        cmap = font.getBestCmap()
        core.require(cmap is not None, 'No Unicode cmap: ' + font_id)
        space = cmap.get(32)
        advance = font['hmtx'][space][0] if space else None
        fonts[font_id] = set(cmap)
        font_reports[font_id] = {
            'nativeName': tree['m_Name'], 'fontNames': tree['m_FontNames'],
            'fontSha256': core.sha(raw), 'nativeAssetSha256': native[name]['sha256'],
            'family': font['name'].getDebugName(1), 'style': font['name'].getDebugName(2),
            'cmapCodepoints': len(cmap), 'spaceAdvance': advance,
            'positiveSpaceAdvance': advance is not None and advance > 0,
        }
        font.close()
    contracts = {}
    for renderer, row in layouts.items():
        if row['renderer'] == 'UnityEngine.UI.Text':
            contracts[renderer] = {'rendererType': row['renderer'],
                                   'size': row['fontData']['fontSize'],
                                   'style': row['fontData']['fontStyle'], 'characterSize': None}
        else:
            core.require(row['renderer'] == 'TextMesh', 'Unknown text renderer: ' + renderer)
            scene, pid = renderer.split(':')
            if scene not in assets:
                raw = (data_root / scene).read_bytes()
                core.require(core.sha(raw) == native[scene]['sha256'] == row['sceneSha256'],
                             'Original TextMesh scene differs: ' + scene)
                assets[scene] = {o.path_id: o for o in UnityPy.load(raw).objects}
            tree = assets[scene][int(pid)].read_typetree()
            core.require({'m_FontSize', 'm_FontStyle', 'm_CharacterSize'} <= set(tree),
                         'Unknown TextMesh contract: ' + renderer)
            contracts[renderer] = {'rendererType': 'TextMesh', 'size': tree['m_FontSize'],
                                   'style': tree['m_FontStyle'],
                                   'characterSize': tree['m_CharacterSize']}
    inputs = {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in
              [source_path, initial_path, layout_path, binding_path, native_path, Path(__file__).resolve()]}
    locales = {}
    for locale in (code for code in core.LOCALES if code != 'en'):
        target_path = core.PROJECT / f'translations/{locale}/translation.json'
        initial_target_path = core.PROJECT / f'translations/{locale}/initial-translation.json'
        glossary_path = core.PROJECT / f'data/games/helltaker/locales/{locale}.json'
        target, it = core.read_json(target_path), core.read_json(initial_target_path)
        core.require(target['locale'] == it['locale'] == locale, 'Locale identity differs')
        core.require(target['sourceFingerprint'] == source['fingerprint'], 'External source differs')
        core.require(set(target['translations']) == set(external), 'External target coverage differs')
        core.require(it['sourceManifestSha256'] == core.sha(initial_path.read_bytes()), 'Initial source differs')
        core.require(target['glossarySha256'] == it['glossarySha256'] == core.sha(glossary_path.read_bytes()),
                     'Glossary differs')
        validate_preserved(initial, it['values'])
        for p in [target_path, initial_target_path, glossary_path]:
            inputs[str(p.relative_to(core.PROJECT))] = core.sha(p.read_bytes())
        required, original, affected = defaultdict(set), defaultdict(set), defaultdict(set)
        profiles, role_counts, unbound = Counter(), Counter(), []

        def account(key, text, baseline, renderer, role):
            core.require(renderer in layouts, 'Unknown renderer: ' + renderer)
            row = layouts[renderer]
            font_id = row['font']
            core.require(font_id in fonts, 'Unknown font: ' + font_id)
            chars = set(map(ord, text))
            required[font_id].update(chars)
            original[font_id].update(map(ord, baseline))
            if chars - fonts[font_id]:
                affected[font_id].add(key)
            fd = contracts[renderer]
            profiles[(font_id, fd['size'], fd['style'], fd['rendererType'], fd['characterSize'], role)] += 1
            role_counts[role] += 1

        for key, row in external.items():
            entry = target['translations'][key]
            core.require(entry['sourceSha256'] == row['sourceSha256'], 'Stale source row: ' + key)
            core.validate_text(row, entry['text'])
            uses = bindings[key]['runtimeBindings']
            if not uses:
                unbound.append({'id': key, 'reviewReferences': bindings[key]['reviewReferences']})
            for consumer in uses:
                core.require(consumer['font'] == layouts[consumer['renderer']]['font'],
                             'Consumer font binding differs: ' + key)
                account(key, entry['text'], row['text'], consumer['renderer'], consumer['role'])
        for row in initial['records']:
            renderer, field = row['id'].rsplit(':', 1)
            core.require(field == 'm_Text', 'Unknown initial field')
            account(row['id'], it['values'][row['id']], row['source'], renderer,
                    'initial-display' if row['role'] == 'localize-display' else 'initial-preserved')
        result = {}
        for font_id in font_ids:
            missing = required[font_id] - fonts[font_id]
            baseline_missing = original[font_id] - fonts[font_id]
            result[font_id] = {
                'requiredCodepoints': sorted(required[font_id]),
                'missingCodepoints': sorted(missing),
                'sourceMissingCodepoints': sorted(baseline_missing),
                'missingAbsentFromSourceRole': sorted(missing - baseline_missing),
                'affectedIds': sorted(affected[font_id]),
            }
        locales[locale] = {
            'externalOccurrences': 565, 'initialDisplay': 404, 'initialPreserved': 331,
            'unboundExternal': unbound, 'roleConsumerOccurrences': dict(role_counts),
            'profiles': [dict(font=f, size=s, style=st, rendererType=rt,
                              characterSize=cs, role=r, occurrences=count)
                         for (f, s, st, rt, cs, r), count in sorted(profiles.items(), key=lambda p: repr(p[0]))],
            'fonts': result,
            'status': 'missing original-font cmap coverage' if any(r['missingCodepoints'] for r in result.values())
                      else 'original-font cmap coverage only; shape/layout/runtime still unverified',
        }
    core.require(len(locales) == 30, 'Incomplete locale catalog')
    return {
        'status': 'read-only full-text font-binding/cmap preflight; no resource or acceptance claim',
        'sourceFingerprint': source['fingerprint'], 'inputs': inputs,
        'originalFonts': font_reports, 'rendererContracts': contracts, 'locales': locales,
        'totals': {'locales': 30, 'externalOccurrences': 16950, 'initialDisplay': 12120,
                   'initialPreserved': 9930, 'nativeRenderers': 735},
        'limits': ['cmap membership does not prove actual glyph outlines, fallback, shaping or native loading.',
                   'Profiles enumerate serialized roles/sizes/styles, not effective screen rectangles or fitting.',
                   'Unbound external IDs need their recorded review references; no default font is guessed.',
                   'Original font deficits are distinguished from target symbols absent from source-role requirements.',
                   'No native launch, font mutation, texture change or installed-game write.'],
        'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    core.require(not args.output.exists(), 'Choose a new immutable output')
    report = audit(args.data_root)
    core.atomic_write(args.output, core.json_bytes(report))
    print({locale: {font: len(row['missingCodepoints']) for font, row in data['fonts'].items()}
           for locale, data in report['locales'].items()})
