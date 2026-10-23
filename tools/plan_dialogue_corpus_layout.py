"""Measure the actual dialogue corpus against bound native body rectangles.

Outputs layout plans, never changes game text or installs resources. Header and
choice widths are reported separately: their overflowing Unity rectangles do not
define a visible screen budget, and native synthetic bold is not modeled here.
"""
import argparse
from io import BytesIO
from pathlib import Path
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_shaping import shape_runs
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow, fit_block, measure
from tools.build_dialogue_scope import load_scope, scope_translation


def plan(candidate, corpus_path):
    source, scope = load_scope()
    corpus = core.read_json(corpus_path)
    core.require(corpus == scope_translation(source, scope, corpus), 'Expected dialogue-scoped draft')
    patch_path = candidate / 'patch.json'
    patch = core.read_json(patch_path)
    core.require(patch['corpusSha256'] == core.sha(corpus_path.read_bytes()), 'Stale candidate corpus')
    core.require(patch['changedObjects'] == [358], 'Expected dialogue font only')
    core.require(patch['patchSha256'] == core.sha((candidate / 'sharedassets0.assets').read_bytes()), 'Changed font asset')
    font_path = candidate / 'VNRevivalSerifRU.ttf'
    font_bytes = font_path.read_bytes()
    core.require(core.sha(font_bytes) == patch['fonts'][0]['fontSha256'], 'Changed measured font')
    font = TTFont(BytesIO(font_bytes))
    cmap = font.getBestCmap()
    for key in scope['included']:
        core.require(set(map(ord, corpus['translations'][key]['text'])) <= set(cmap), 'Missing glyph: ' + key)
    bindings_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    inventory_path = core.PROJECT / 'evidence/native-layout-inventory-01.json'
    bindings = core.read_json(bindings_path)
    inventory = {r['id']: r for r in core.read_json(inventory_path)['rows']}
    layouts, failures, controls, preserved = {}, {}, [], {}
    missing_origins = {r['origin'] for r in bindings['originalMissingSourceReferences']}
    for block in bindings['dialogueBlocks']:
        ids = block['sourceIdsInOrder']
        if not ids:
            controls.append(block['id'])
            continue
        if None in ids:
            core.require(block['id'] in missing_origins and all(key is None for key in ids),
                         'New or mixed missing source reference: ' + block['id'])
            preserved[block['id']] = 'Existing missing source reference; retain original node unchanged.'
            continue
        core.require(set(ids) <= set(scope['included']) | set(scope['protectedRows']),
                     'Body references excluded visible text: ' + block['id'])
        if not set(ids) & set(scope['included']):
            preserved[block['id']] = 'Protected-only source values; retain original node and rows unchanged.'
            continue
        native = inventory[block['renderer']]
        size = native['serializedLocalSize']
        core.require(native['font'] == 'sharedassets0.assets:358' and
                     native['fontData']['fontSize'] == 36 and size == {'x': 960.0, 'y': 120.0},
                     'Changed native body contract: ' + block['id'])
        records = [{'id': key, 'text': corpus['translations'][key]['text']
                    if key in scope['included'] else source['records'][key]['text']} for key in ids]
        try:
            result = fit_block(records, font_bytes, corpus['locale'],
                               [LayoutBudget(size['x'], size['y'], 60, n) for n in (36,34,32,30,28,26,24)],
                               max_lines=2)
            layouts[block['id']] = result
            result['renderer'] = block['renderer']
            result['bodyStyleOverride'] = block['bodyStyleOverride']
        except LayoutOverflow as error:
            failures[block['id']] = {'sourceIds': ids, 'reason': str(error)}
    other = []
    for key, row in scope['included'].items():
        for consumer in row['runtimeBindings']:
            if consumer['role'] == 'dialogue-body':
                continue
            native = inventory[consumer['renderer']]
            text = corpus['translations'][key]['text']
            metrics = measure(shape_runs(text, font_bytes, corpus['locale']), font_bytes,
                              native['fontData']['fontSize'])
            other.append({'sourceId': key, **consumer, 'metrics': metrics,
                          'status': 'measured only; visible native budget and bold acceptance pending'})
    return {'status': 'full-corpus static layout planning; no runtime acceptance',
            'locale': corpus['locale'], 'inputs': {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes())
               for p in [corpus_path, patch_path, font_path, bindings_path, inventory_path,
                         Path(__file__).resolve(), core.PROJECT / 'helltaker_localization/display_shaping.py',
                         core.PROJECT / 'helltaker_localization/display_layout.py']},
            'counts': {'dialogueRecords': len(scope['included']), 'bodyBlocks': len(layouts) + len(failures),
                       'planned': len(layouts), 'overflow': len(failures), 'controlOnlyNodes': len(controls),
                       'otherConsumers': len(other), 'preservedNodes': len(preserved)},
            'layouts': layouts, 'overflow': failures, 'controlOnlyNodes': controls, 'otherConsumers': other,
            'preservedNodes': preserved,
            'limits': ['HarfBuzz outline measurements are not Unity native text generation.',
                       'Bold speaker-control 666 and headers require native weight/width acceptance.',
                       'No choice/header visible fit claim from overflowing serialized rectangles.',
                       'Plans preserve source record boundaries; no wording shortened or omitted.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--corpus', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = plan(args.candidate.resolve(), args.corpus.resolve())
    core.atomic_write(args.output, core.json_bytes(report))
    print(report['counts'])
