"""Create an immutable editorial closure from actual changes and native consumers."""
import argparse
from pathlib import Path
import re
from helltaker_localization import core


def build(cycle, locale, output):
    core.require(not output.exists(), 'Audit closure output already exists')
    source = core.validate_source(core.read_json(core.SOURCE))
    scope = core.read_json(core.PROJECT / 'resources/dialogue-scope.json')
    findings = core.read_json(cycle / 'findings.json')
    before_path = cycle / 'before-review-rows.json'
    core.require(core.sha(before_path.read_bytes()) == findings['reviewedRowsSha256'], 'Reviewed rows changed')
    before = {r['id']: r for r in core.read_json(before_path)}
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    target = core.read_json(target_path)
    core.require(target['sourceFingerprint'] == source['fingerprint'], 'Changed source')
    core.require(set(before) == set(target['translations']) == set(scope['included']), 'Audit coverage differs')
    for key, row in before.items():
        core.require(row['source'] == source['records'][key]['text'] and
                     row['sourceSha256'] == source['records'][key]['sourceSha256'], 'Audit source row changed')
    changed = {k for k in before if before[k]['target'] != target['translations'][k]['text']}
    core.require(changed == {f['id'] for f in findings['findings']}, 'Unrecorded or unapplied correction')
    for finding in findings['findings']:
        key = finding['id']
        core.require(before[key]['target'] == finding['before'] and
                     target['translations'][key]['text'] == finding['after'], 'Correction delta changed')
    bindings_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    objects_path = core.PROJECT / 'evidence/scene-fields-v2/objects.json'
    objects = {r['id']: r for r in core.read_json(objects_path)}
    catalog_path = core.PROJECT / 'resources/dialogue-editorial-regressions.json'
    catalog = core.read_json(catalog_path)
    bindings = scope['included']
    origins = {r['origin'] for key in changed for r in bindings[key]['runtimeBindings']}
    renderers = {r['renderer'] for key in changed for r in bindings[key]['runtimeBindings']}
    neighbors = set(origins)
    native_context = {}
    # Stable serialization is part of the audit fingerprint contract: set/hash
    # iteration order must not change immutable evidence between processes.
    for origin in sorted(origins):
        match = re.fullmatch(r'(.+):dialogueArray\[(\d+)\]', origin)
        core.require(match is not None, 'Unsupported audit consumer topology')
        owner, index = match.groups(); index = int(index)
        nodes = objects[owner]['fields']['dialogueArray']
        related = {index} | {i for i, node in enumerate(nodes) if index in node['outcome']}
        related |= {i for i in nodes[index]['outcome'] if 0 <= i < len(nodes)}
        for i in sorted(related):
            key = f'{owner}:dialogueArray[{i}]'
            neighbors.add(key)
            native_context[key] = nodes[i]
    repeated_source = {before[k]['source'] for k in changed}
    repeated_target = {before[k]['target'] for k in changed} | {target['translations'][k]['text'] for k in changed}
    components = {'changed': changed, 'conceptContext': set(findings['conceptContextIds']),
                  'repetitions': set(), 'nativeExchange': set(), 'sharedRenderer': set(),
                  'mandatoryRegressions': set(catalog['explicitIds'])}
    for key, row in before.items():
        consumers = bindings[key]['runtimeBindings']
        if row['source'] in repeated_source or row['target'] in repeated_target or target['translations'][key]['text'] in repeated_target:
            components['repetitions'].add(key)
        if any(r['origin'] in neighbors for r in consumers):
            components['nativeExchange'].add(key)
        if any(r['renderer'] in renderers for r in consumers):
            components['sharedRenderer'].add(key)
        if any(r['role'] in ('speaker-header', 'choice-label') for r in consumers) or core.protected_display_values(row['source']) or row['source'] == '•  ???  •':
            components['mandatoryRegressions'].add(key)
    closure = set().union(*components.values())
    core.require(closure <= set(scope['included']), 'Unknown closure ID')
    ordered = lambda ids: [key for key in source['records'] if key in ids]
    output_rows = [{**before[k], 'target': target['translations'][k]['text'], 'before': before[k]['target']}
                   for k in ordered(closure)]
    paths = [core.SOURCE, target_path, before_path, cycle / 'findings.json', catalog_path, bindings_path,
             objects_path, core.PROJECT / 'resources/dialogue-scope.json',
             core.PROJECT / f'data/games/helltaker/locales/{locale}.json', Path(__file__).resolve()]
    payloads = {'changed-ids.json': ordered(changed), 'closure-ids.json': ordered(closure),
                'components.json': {name: ordered(ids) for name, ids in components.items()},
                'review-rows.json': output_rows,
                'runtime-context.json': {'nodes': native_context,
                    'note': 'Nontranslatable original node fields, including outcomes; never counted as translation IDs.',
                    'sharedResource': 'Font 358 and full dialogue layout must be rebuilt and verified for the final target corpus.'}}
    encoded = {name: core.json_bytes(value) for name, value in payloads.items()}
    manifest = {'status': 'ready for independent diff review; not independently accepted', 'locale': locale,
                'sourceFingerprint': source['fingerprint'], 'changedCount': len(changed), 'closureCount': len(closure),
                'inputs': {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in paths},
                'files': {p: core.sha(raw) for p, raw in encoded.items()},
                'serialization': 'UTF-8 JSON, LF, final newline',
                'selector': 'Actual changed IDs, recorded concept dependencies, exact source/old/new target repetitions, '
                            'native outcome predecessors/successors, same native text renderers and mandatory regression selectors.'}
    output.mkdir(parents=True)
    for name, raw in encoded.items():
        core.atomic_write(output / name, raw)
    core.atomic_write(output / 'manifest.json', core.json_bytes(manifest))
    return {'changed': len(changed), 'closure': len(closure)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cycle', type=Path, required=True)
    parser.add_argument('--locale', required=True, choices=core.LOCALES)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(build(args.cycle.resolve(), args.locale, args.output.resolve()))
