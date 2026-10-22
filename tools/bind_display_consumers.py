"""Join reviewed source records to pinned native fields without inventing runtime routes."""
import argparse
from collections import Counter
import json
from pathlib import Path
from helltaker_localization import core

INPUTS = {
    'source': 'resources/source.json',
    'layouts': 'evidence/native-layout-inventory-01.json',
    'scene': 'evidence/scene-fields-v2/scene-contract-v4.json',
    'reconciliation': 'evidence/initial-runtime-reconciliation.json',
    'classification': 'resources/initial-text-classification.json',
    'consumers': 'evidence/initial-text-consumers-01.json',
    'objects': 'evidence/scene-fields-v2/objects.json',
    'il': 'evidence/scene-fields-v2/all-game-qualified-v2.il.txt',
}


def bind(data):
    source = data['source']['records']
    objects = {row['id']: row for row in data['objects']}
    core.require(len(objects) == len(data['objects']), 'Duplicate decoded object ID')
    style_method = data['il'].split('METHOD GoalSprite+<Dialogue>d__58::MoveNext\n', 1)[1].split('\nMETHOD ', 1)[0]
    core.require(core.sha(style_method.encode()) == '8f90be9bb469f8a89ebbbeeff4149e4285c7c0b9d7266b50f863e4081c90e492',
                 'Dialogue style method changed; dispatch review required')
    layouts = {r['id']: r for r in data['layouts']['rows']}
    consumer_graph = {r['id']: r for r in data['consumers']['renderers']}
    fields = {}
    for row in layouts.values():
        for consumer in row.get('consumers', []):
            key = (consumer['component'], consumer['field'])
            core.require(key not in fields or fields[key] == row['id'], 'Ambiguous native consumer field')
            fields[key] = row['id']
    external = {key: {'sourceSha256': r['sourceSha256'], 'runtimeBindings': [], 'reviewReferences': []}
                for key, r in source.items() if r['role'] == 'visible-text'}
    protected = {key: {'sourceSha256': r['sourceSha256'], 'runtimeBindings': [], 'reviewReferences': [],
                       'policy': 'preserve-exactly; not a translation unit'}
                 for key, r in source.items() if r['role'] == 'preserve-exactly'}
    all_records = {**external, **protected}
    unresolved = []
    blocks = []

    def add(record, field, origin, role):
        key = record['sourceId']
        if key is None:
            core.require(record.get('status') in ('source-index-out-of-range', 'unresolved-table'), 'Unknown missing source reference')
            unresolved.append({'origin': origin, 'index': record['index'], 'status': record['status']})
            return None
        core.require(key in source and record['text'] == source[key]['text'], 'Source reference changed: ' + str(key))
        core.require(key in all_records, 'Unknown source record policy')
        core.require(field in layouts, 'Unresolved native renderer')
        row = layouts[field]
        edge = {'renderer': field, 'font': row['font'], 'serializedFontStyle': row['fontData']['fontStyle'],
                'serializedFontSize': row['fontData']['fontSize'], 'origin': origin, 'role': role}
        if role == 'dialogue-body':
            edge['runtimeStyleBoundary'] = 'Speaker control 666 writes bold only when Unity considers newChara non-null; prior state and rich text must be evaluated before treating serialized style as effective style.'
        all_records[key]['runtimeBindings'].append(edge)
        return key

    for node in data['scene']['dialogueElements']:
        component = node['id'].split(':dialogueArray[')[0]
        index = int(node['id'].split(':dialogueArray[')[1][:-1])
        native_node = objects[component]['fields']['dialogueArray'][index]
        core.require(native_node['name'] == node['speakerControlValue'], 'Dialogue speaker control changed')
        pointer = native_node['newChara']
        style_write = None
        if node['speakerControlValue'] == 666 and pointer['pathId'] != 0:
            style_write = {'fontStyle': 1, 'guard': 'Unity Object.op_Inequality(newChara, null)',
                           'serializedNewChara': pointer,
                           'status': 'Conditional write; serialized pointer does not establish runtime object lifetime'}
        def renderer(field):
            core.require((component, field) in fields, 'Missing native consumer field: ' + component + field)
            return fields[(component, field)]
        if node['speaker'] is not None:
            add(node['speaker'], renderer('.nameText'), node['id'], 'speaker-header')
        speech_ids = []
        for record in node['speech']:
            key = add(record, renderer('.dialogueText'), node['id'], 'dialogue-body')
            speech_ids.append(key)
        for index, record in enumerate(node['choices']):
            add(record, renderer(f'.buttonTextArray[{index}]'), node['id'], 'choice-label')
        blocks.append({'id': node['id'], 'component': component,
                       'renderer': renderer('.dialogueText'), 'sourceIdsInOrder': speech_ids,
                       'assembly': node['assembly'], 'speakerControlValue': node['speakerControlValue'],
                       'bodyStyleWrite': style_write,
                       'effectiveBodyStyle': 'Unresolved: requires entry state, runtime guard and rich-text evaluation',
                       'boundary': 'Serialized source topology; does not certify reachability or native fit'})

    for record in data['reconciliation']['records']:
        field = record['id'].rsplit(':m_Text', 1)[0]
        core.require(field in layouts, 'Reconciliation renderer missing')
        row = layouts[field]
        rule = record['runtimeRule']
        graph = consumer_graph[record['id']]
        core.require(graph['rawSha256'] == row['objectSha256'], 'Consumer graph object changed')
        actual = graph['directConsumers'] + graph['indirectConsumers']
        volume = rule.startswith('Bound volume label selects menuTxt[14 + saved volume 0..3].')
        role = None
        if volume:
            core.require(any(c['class'] == 'pauseMenu' and c['field'] in ('.volumeText[0]', '.volumeText[1]')
                             for c in row['consumers']), 'Volume dispatch lacks actual consumer')
            core.require([r['id'] for r in record['runtimeSources']] == [f'local/m.json:L00{i}' for i in range(15, 19)], 'Volume source range changed')
            role = 'volume-level'
        elif rule.startswith('Bound pauseMenu field gets this external value at Start.'):
            core.require(any(c['class'] == 'pauseMenu' for c in actual), 'Menu dispatch lacks actual consumer')
            role = 'menu-label'
        elif rule.startswith('pauseMenu.Start assigns menuTxt[9], then dlcTxt[1]'):
            core.require(any(c['class'] == 'pauseMenu' and c['field'] == '.buttonText[4]' for c in actual), 'Conditional menu dispatch lacks consumer')
            role = 'conditional-menu-label'
        elif rule.startswith('widgetScript.OnEnable loads m2; ChapterChange'):
            core.require(any(c['class'] == 'widgetScript' and c['field'] == '.chapterTitle' for c in actual), 'Chapter title lacks consumer')
            role = 'chapter-title'
        elif rule.startswith('bossHp.Start selects menuTxt[currentLevel];'):
            core.require(any(c['class'] == 'bossHp' and c['field'] == '.title' for c in actual), 'Boss title lacks consumer')
            role = 'boss-title'
        for item in record['runtimeSources']:
            key = item['id']
            core.require(key in all_records and source[key]['text'] == item['text'], 'Reconciliation source changed')
            if role:
                indirect = [c for c in actual if c.get('source')]
                core.require(not indirect or any(c['source'] == key for c in indirect), 'Indirect consumer source changed')
                add({'sourceId': key, 'text': item['text']}, field, record['id'], role)
                all_records[key]['runtimeBindings'][-1]['runtimeRule'] = rule
            else:
                all_records[key]['reviewReferences'].append({'renderer': field, 'runtimeRule': record['runtimeRule'],
                    'status': 'Review relationship only; not promoted to runtime dispatch binding'})

    # Reviewed Credits.Start selects one of the two menu tables by the serialized
    # dlc Boolean, then indexes txtNumber into the exact referenced Text field.
    method = data['il'].split('METHOD Credits::Start\n', 1)[1].split('\nMETHOD ', 1)[0]
    core.require(core.sha(method.encode()) == 'ae257b32902d481356db510b8d27c8958ef213eea9c9d1e1ada4b9bc275cd2ce', 'Credits method changed; dispatch review required')
    for component in data['objects']:
        if component['class'] != 'Credits':
            continue
        props = component['fields']
        pointer = props['creditsText']
        core.require(pointer['fileId'] == 0, 'External credits renderer requires resolution')
        field = component['id'].split(':')[0] + ':' + str(pointer['pathId'])
        core.require(fields.get((component['id'], '.creditsText')) == field, 'Credits renderer mismatch')
        table = 'localHM/hm_m.json' if props['dlc'] else 'local/m.json'
        key = f"{table}:L{props['txtNumber'] + 1:04d}"
        core.require(key in source, 'Credits source index out of range')
        add({'sourceId': key, 'text': source[key]['text']}, field, component['id'], 'credit-line')

    initial = []
    protected_initial = []
    for record in data['classification']['records']:
        field = record['id'].rsplit(':m_Text', 1)[0]
        row = layouts[field]
        core.require(record['rawSha256'] == row['objectSha256'], 'Initial source object changed')
        if record['role'] == 'preserve-exactly':
            protected_initial.append({'sourceId': record['id'], 'renderer': field,
                                      'sourceSha256': core.sha(record['source'].encode()),
                                      'policy': 'preserve-exactly; not a translation unit'})
            continue
        core.require(record['role'] == 'localize-display', 'Unknown initial field policy')
        initial.append({'sourceId': record['id'], 'sourceSha256': core.sha(record['source'].encode()),
                        'renderer': field, 'font': row['font'], 'fontStyle': row['fontData']['fontStyle'],
                        'fontSize': row['fontData']['fontSize'], 'scope': 'Initial display field; runtime replacement is separate'})
    counts = {'externalVisibleRecords': len(external), 'externalWithRuntimeBinding': sum(bool(r['runtimeBindings']) for r in external.values()),
              'initialDisplayFields': len(initial), 'initialProtectedFields': len(protected_initial), 'dialogueNodes': len(blocks),
              'knownMissingSourceReferences': dict(Counter(r['status'] for r in unresolved)),
              'runtimeRoles': dict(Counter(e['role'] for r in external.values() for e in r['runtimeBindings']))}
    return {'status': 'partial-source-to-layout-binding; unresolved dispatch remains explicit', 'counts': counts,
            'external': external, 'protected': protected, 'initial': initial, 'protectedInitial': protected_initial,
            'dialogueBlocks': blocks, 'originalMissingSourceReferences': unresolved,
            'remainingExternalIds': [key for key, row in external.items() if not row['runtimeBindings']],
            'limits': ['No target translation or native runtime acceptance.',
                       'Known original out-of-range references retain earlier repair/dormancy dispositions; no invented text.',
                       'Review-only relationships cannot be used as proven dispatch routes.',
                       'Native widths, overflow, markup and row-preserving wrapping still require compiler and renderer checks.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    core.require(not args.output.exists(), 'Retain prior evidence')
    data = {key: ((core.PROJECT / path).read_text() if key == 'il' else core.read_json(core.PROJECT / path))
            for key, path in INPUTS.items()}
    core.validate_source(data['source'])
    hashes = {path: core.sha((core.PROJECT / path).read_bytes()) for path in INPUTS.values()}
    for key, metadata in [('layouts', 'inputs'), ('scene', 'inputHashes'), ('reconciliation', 'bindings')]:
        for path, digest in data[key][metadata].items():
            if path in hashes:
                core.require(hashes[path] == digest, 'Upstream binding changed: ' + path)
    core.require(data['consumers']['decodedObjectsSha256'] == hashes[INPUTS['objects']], 'Decoded object evidence changed')
    result = bind(data)
    result['inputs'] = hashes
    result['recipeSha256'] = core.sha(Path(__file__).read_bytes())
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result['counts']))


if __name__ == '__main__':
    main()
