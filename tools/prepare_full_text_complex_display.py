"""Compile all bound complex-script text into two font-specific PUA carriers.

Dialogue bodies use the established explicit budgets. Every other consumer is
encoded at its actual serialized size with an intrinsic measurement budget;
that budget deliberately establishes no effective UI screen-fit acceptance.
"""
import argparse
from collections import defaultdict
from io import BytesIO
import math
import importlib.metadata
import platform
from pathlib import Path

import UnityPy
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_compiler import compile_blocks
from helltaker_localization.display_layout import LayoutBudget, measure
from helltaker_localization.display_shaping import shape_runs, IcuBidi
from helltaker_localization.font_normalization import normalize_donor
from tools.classify_initial_text import validate_preserved
from tools.compile_translation import compile_wording
from tools.compile_initial_wording import compile_wording as compile_initial

LOCALES = ('ar', 'fa', 'he', 'hi', 'th')


def prepare(locale, data_root, output):
    core.require(locale in LOCALES, 'Explicit complex-script locale required')
    core.require(not output.exists() and core.PROJECT / 'build' in output.resolve().parents,
                 'Choose a new project build output')
    source = core.validate_source(core.read_json(core.SOURCE))
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    wording_path = core.PROJECT / f'translations/{locale}/wording.json'
    initial_path = core.PROJECT / f'translations/{locale}/initial-translation.json'
    initial_wording_path = core.PROJECT / f'translations/{locale}/initial-wording.json'
    glossary_path = core.PROJECT / f'data/games/helltaker/locales/{locale}.json'
    target, initial = core.read_json(target_path), core.read_json(initial_path)
    core.require(compile_wording(source, core.read_json(wording_path), locale) == target, 'Authored target differs')
    core.require(initial['locale'] == locale and initial['kind'] == 'draft' and
                 initial['glossarySha256'] == target['glossarySha256'] == core.sha(glossary_path.read_bytes()),
                 'Initial/glossary identity differs')
    classification_path = core.PROJECT / 'resources/initial-text-classification.json'
    classification = core.read_json(classification_path)
    core.require(initial['sourceManifestSha256'] == core.sha(classification_path.read_bytes()), 'Initial source differs')
    validate_preserved(classification, initial['values'])
    core.require(core.json_bytes(compile_initial(classification, core.read_json(initial_wording_path), locale))
                 == initial_path.read_bytes(), 'Initial authored target differs')
    binding_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    inventory_path = core.PROJECT / 'evidence/native-layout-inventory-01.json'
    manifest_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    bindings, native = core.read_json(binding_path), core.read_json(manifest_path)
    for name, digest in bindings['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Consumer topology input changed: ' + name)
    inventory = {r['id']: r for r in core.read_json(inventory_path)['rows']}
    raw = (data_root / 'sharedassets0.assets').read_bytes()
    core.require(core.sha(raw) == native['sharedassets0.assets']['sha256'], 'Original font asset changed')
    asset = next(o.assets_file for o in UnityPy.load(raw).objects)
    originals = {pid: bytes(asset.objects[pid].read_typetree()['m_FontData']) for pid in (358, 359)}
    dependencies = [core.SOURCE, target_path, wording_path, initial_path, initial_wording_path, glossary_path, classification_path,
                    binding_path, inventory_path, manifest_path, Path(__file__).resolve()]
    if locale in ('ar', 'fa'):
        donor = originals[359]
        donor_path = None
    else:
        vendor = core.PROJECT / 'resources/fonts/vendor/noto-complex'
        donor_path = vendor / ('NotoSans' + {'he': 'Hebrew', 'hi': 'Devanagari', 'th': 'Thai'}[locale] + 'Latin-Regular.ttf')
        donor = donor_path.read_bytes()
        provenance = core.read_json(vendor / 'provenance.json')
        core.require(core.sha(donor) == provenance['outputs'][donor_path.name]['sha256'], 'Complex donor changed')
        dependencies += [donor_path, vendor / 'provenance.json', vendor / 'OFL-1.1.txt']
    dependencies += [core.PROJECT / 'helltaker_localization' / name for name in
                     ('display_compiler.py', 'display_layout.py', 'display_shaping.py', 'display_baking.py',
                      'font_normalization.py', 'core.py')]
    dependencies += [core.PROJECT / 'requirements-native.lock']
    dependencies += [core.PROJECT / 'tools' / name for name in
                     ('compile_translation.py', 'compile_initial_wording.py', 'classify_initial_text.py')]
    inputs = {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in dependencies}
    donors, normalizations = {}, {}
    for pid in (358, 359):
        donors[pid], normalizations[pid] = normalize_donor(
            originals[pid], donor, f'VN Prepared {locale} ' + ('Body' if pid == 358 else 'Display'))
    values = {k: row['text'] for k, row in target['translations'].items()}
    core.require(len(values) == 565, 'Incomplete external source')
    blocks, budgets, sizes, limits = defaultdict(list), defaultdict(dict), defaultdict(dict), defaultdict(dict)
    body, inline, initial_nodes, initial_groups = {}, {}, {}, {}
    preserved, controls = {}, []
    missing = {r['origin'] for r in bindings['originalMissingSourceReferences']}
    for row in bindings['dialogueBlocks']:
        node, ids = row['id'], row['sourceIdsInOrder']
        if not ids:
            controls.append(node)
            continue
        if None in ids:
            core.require(node in missing and all(i is None for i in ids), 'Unknown missing-source node')
            preserved[node] = 'Original missing source reference; preserve unchanged'
            continue
        if not any(i in values for i in ids):
            preserved[node] = 'Original protected-only node; preserve unchanged'
            continue
        renderer = inventory[row['renderer']]
        core.require(renderer['font'] == 'sharedassets0.assets:358' and renderer['fontData']['fontSize'] == 36
                     and renderer['serializedLocalSize'] == {'x': 960.0, 'y': 120.0}, 'Changed body geometry')
        records = [{'id': i, 'text': values.get(i, source['records'][i]['text'])} for i in ids]
        block = {'nodeId': node, 'records': records,
                 'indices': [source['records'][i]['line'] - 1 for i in ids],
                 'expectedSourceRows': [r['text'] for r in records]}
        blocks[358].append(block)
        budgets[358][node] = [LayoutBudget(960, 120, 60, n) for n in (36, 34, 32, 30, 28, 26, 24)]
        sizes[358][node], limits[358][node], body[node] = 36, 2, row
    donor_faces = {pid: TTFont(BytesIO(data)) for pid, data in donors.items()}
    original_faces = {pid: TTFont(BytesIO(data)) for pid, data in originals.items()}

    def add_intrinsic(node, key, text, font_id, size):
        core.require(font_id in ('sharedassets0.assets:358', 'sharedassets0.assets:359') and type(size) is int and size > 0,
                     'Unknown changed UI font profile')
        pid = int(font_id.split(':')[1])
        donor_face = donor_faces[pid]
        metrics = measure(shape_runs(text, donors[pid], locale), donors[pid], size)
        target_face = original_faces[pid]
        scale = target_face['head'].unitsPerEm / donor_face['head'].unitsPerEm
        high = max(target_face['hhea'].ascent, math.ceil(donor_face['head'].yMax * scale))
        low = min(target_face['hhea'].descent, math.floor(donor_face['head'].yMin * scale))
        height = math.ceil((high - low + target_face['hhea'].lineGap) / target_face['head'].unitsPerEm * size) + 4
        width = max(1, math.ceil(metrics['widthPx']) + len(text) + 4)
        blocks[pid].append({'nodeId': node, 'records': [{'id': key, 'text': text}]})
        budgets[pid][node] = [LayoutBudget(width, height, height, size)]
        sizes[pid][node], limits[pid][node] = size, 1
        return pid

    for key, entry in bindings['external'].items():
        consumers = entry['runtimeBindings']
        if not consumers:
            continue  # Three unbound logical rows retain their explicit review references.
        roles = {r['role'] for r in consumers}
        core.require(len(roles) == 1, 'Mixed external display ownership requires separate routing')
        if roles == {'dialogue-body'}:
            continue
        profiles = {(r['font'], r['serializedFontSize']) for r in consumers}
        core.require(len(profiles) == 1, 'Multi-font/size external field requires separate routing')
        font_id, size = next(iter(profiles))
        node = 'inline:' + key
        pid = add_intrinsic(node, key, values[key], font_id, size)
        inline[key] = {'node': node, 'font': pid, 'role': next(iter(roles)), 'consumers': consumers}
    for row in bindings['initial']:
        key = row['sourceId']
        text = initial['values'][key]
        group = (row['font'], row['fontSize'], text)
        if group not in initial_groups:
            node = 'initial:' + key
            pid = add_intrinsic(node, key, text, row['font'], row['fontSize'])
            initial_groups[group] = (node, pid)
        node, pid = initial_groups[group]
        initial_nodes[key] = {'node': node, 'font': pid, 'renderer': row['renderer'], 'logical': text}
    core.require(len(initial_nodes) == 404 and len(body) == 402, 'Incomplete compile workload')
    compiled, encoded, font_payloads, compilations = {}, {}, {}, {}
    for pid in (358, 359):
        print(f'Compiling {locale} font {pid}: {len(blocks[pid])} unique rendering nodes', flush=True)
        prepared, strings, font, metadata = compile_blocks(
            blocks[pid], originals[pid], donors[pid], locale, budgets[pid], native_sizes=sizes[pid],
            line_limits=limits[pid], font_family=f'VN Full {locale} ' + ('Body' if pid == 358 else 'Display'))
        for layout in metadata['layouts'].values():
            for line in layout['lines']:
                if 'shaped' in line:
                    line['shapingSha256'] = core.fingerprint(line.pop('shaped'))
        compiled[pid], encoded[pid], font_payloads[pid], compilations[pid] = prepared, strings, font, metadata
    body_blocks = {b['nodeId']: b for b in compiled[358] if b['nodeId'] in body}
    inline_values = {}
    for key, entry in inline.items():
        strings = encoded[entry['font']][entry['node']]
        core.require(len(strings) == 1, 'Inline record split unexpectedly')
        inline_values[key] = strings[0]
    initial_values = {}
    for key, entry in initial_nodes.items():
        strings = encoded[entry['font']][entry['node']]
        core.require(len(strings) == 1, 'Initial record split unexpectedly')
        initial_values[key] = strings[0]
    unbound = {k: {'logical': values[k], 'reviewReferences': r['reviewReferences']}
               for k, r in bindings['external'].items() if not r['runtimeBindings']}
    core.require(len(unbound) == 3 and set(inline_values) | {r['id'] for b in body_blocks.values() for r in b['records']}
                 >= set(values) - set(unbound), 'Bound external text escaped compilation')
    payloads = {'body-blocks.json': body_blocks, 'body-encoded.json': {n: encoded[358][n] for n in body},
                'inline-encoded.json': inline_values, 'initial-encoded.json': initial_values,
                'inline-bindings.json': inline, 'initial-bindings.json': initial_nodes,
                'compilation.json': compilations, 'unbound-logical.json': unbound,
                'preserved-nodes.json': preserved, 'control-nodes.json': controls}
    for name, digest in inputs.items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during compilation')
    output.mkdir(parents=True)
    for name, value in payloads.items():
        core.atomic_write(output / name, core.json_bytes(value))
    for pid, data in font_payloads.items():
        core.atomic_write(output / f'font-{pid}.ttf', data)
        core.atomic_write(output / f'donor-{pid}.ttf', donors[pid])
    report = {'locale': locale, 'sourceFingerprint': source['fingerprint'], 'inputs': inputs,
              'runtimeVersions': {'python': platform.python_version(), 'UnityPy': importlib.metadata.version('UnityPy'),
                                  'fontTools': importlib.metadata.version('fonttools'), 'uharfbuzz': hb.__version__,
                                  'harfbuzz': hb.version_string(), **IcuBidi().versions},
              'status': 'All bound text compiled to font-specific shaped carriers; static only, no native acceptance',
              'counts': {'externalLogical': 565, 'boundExternal': 562, 'unboundLogical': 3,
                         'bodyBlocks': 402, 'initialDisplay': 404, 'initialProtected': 331,
                         'initialRenderingGroups': len(initial_groups), 'inlineFields': len(inline)},
              'fontFamilies': {str(pid): f'VN Full {locale} ' + ('Body' if pid == 358 else 'Display') for pid in (358, 359)},
              'fontMetrics': {str(pid): compilations[pid]['fontMetrics'] for pid in (358, 359)},
              'donorNormalization': normalizations,
              'fontSha256': {str(pid): core.sha(data) for pid, data in font_payloads.items()},
              'donor': str(donor_path.relative_to(core.PROJECT)) if donor_path else 'Original embedded Amiri font 359',
              'budgets': {'body': '960x120, two explicit 60px cells; existing complex-script sizes 36..24',
                          'other': 'Intrinsic whole-string measurement at actual serialized size; no screen-fit claim'},
              'files': {p.relative_to(output).as_posix(): core.sha(p.read_bytes()) for p in output.iterdir() if p.is_file()},
              'limits': ['Original outlines, advances and cmap entries preserved; added positioned PUA clusters are font-bound.',
                         'No native bold, non-body effective UI budget, readability, platform or release acceptance.',
                         'Three unbound source rows retained logically; no renderer or default font guessed.',
                         'Repeated initial renderings share compilation, every one of the 404 stable IDs stays explicitly mapped.'],
              'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False}
    core.atomic_write(output / 'display.json', core.json_bytes(report))
    return report['counts']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', required=True, choices=LOCALES)
    parser.add_argument('--data-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(prepare(args.locale, args.data_root, args.output))
