"""Build an immutable review closure for external and initial native text together."""
import argparse
from pathlib import Path
import re
from helltaker_localization import core


def build(cycle, locale, output):
    core.require(locale in core.LOCALES and locale != 'en', 'Explicit non-source locale required')
    core.require(not output.exists(), 'Audit closure output already exists')
    paths = {}

    def read(path):
        path = Path(path).resolve()
        paths[str(path.relative_to(core.PROJECT))] = core.sha(path.read_bytes())
        return core.read_json(path)

    source = core.validate_source(read(core.SOURCE))
    initial = read(core.PROJECT / 'resources/initial-text-classification.json')
    target = read(core.PROJECT / f'translations/{locale}/translation.json')
    initial_target = read(core.PROJECT / f'translations/{locale}/initial-translation.json')
    glossary = core.PROJECT / f'data/games/helltaker/locales/{locale}.json'
    core.require(target['locale'] == initial_target['locale'] == locale, 'Target locale mismatch')
    core.require(target['sourceFingerprint'] == source['fingerprint'], 'Stale external source')
    core.require(target['glossarySha256'] == initial_target['glossarySha256'] == core.sha(glossary.read_bytes()),
                 'Stale glossary')
    core.require(initial_target['sourceManifestSha256'] == core.sha(core.json_bytes(initial)), 'Stale initial source')
    paths[str(glossary.relative_to(core.PROJECT))] = core.sha(glossary.read_bytes())
    source_rows = {key: row['text'] for key, row in source['records'].items() if row['role'] == 'visible-text'}
    core.require(set(target['translations']) == set(source_rows), 'External target coverage mismatch')
    values = {key: row['text'] for key, row in target['translations'].items()}
    for key, value in values.items():
        core.require(target['translations'][key]['sourceSha256'] == source['records'][key]['sourceSha256'], 'Stale target row')
        core.validate_text(source['records'][key], value)
    from tools.classify_initial_text import validate_preserved
    validate_preserved(initial, initial_target['values'])
    for row in initial['records']:
        if row['role'] == 'localize-display':
            core.require(row['id'] not in source_rows, 'Duplicate cross-surface ID')
            source_rows[row['id']] = row['source']
            values[row['id']] = initial_target['values'][row['id']]
    before_path = cycle / 'before-review-rows.json'
    before_rows = read(before_path)
    before = {row['id']: row for row in before_rows}
    core.require(len(before) == len(before_rows) and before.keys() == source_rows.keys(), 'Semantic coverage mismatch')
    core.require(all(row['source'] == source_rows[key] for key, row in before.items()), 'Reviewed source differs')
    findings = read(cycle / 'findings.json')
    core.require(findings['reviewedRowsSha256'] == core.sha(before_path.read_bytes()), 'Reviewed rows changed')
    changed = {key for key in before if before[key]['target'] != values[key]}
    core.require(changed == {row['id'] for row in findings['findings']} and len(changed) == len(findings['findings']),
                 'Unrecorded, duplicate or unapplied correction')
    for row in findings['findings']:
        core.require(row['before'] == before[row['id']]['target'] and row['after'] == values[row['id']], 'Correction differs')
    bindings = read(core.PROJECT / 'evidence/display-consumer-bindings-04.json')['external']
    objects = {row['id']: row for row in read(core.PROJECT / 'evidence/scene-fields-v2/objects.json')}
    catalog = read(core.PROJECT / 'resources/dialogue-editorial-regressions.json')
    scope = read(core.PROJECT / 'resources/dialogue-scope.json')
    origins = {row['origin'] for key in changed if key in bindings for row in bindings[key]['runtimeBindings']}
    renderers = {row['renderer'] for key in changed if key in bindings for row in bindings[key]['runtimeBindings']}
    neighbors, context = set(origins), {}
    for origin in sorted(origins):
        match = re.fullmatch(r'(.+):dialogueArray\[(\d+)\]', origin)
        core.require(match is not None, 'Unclassified consumer topology')
        owner, index = match.groups(); index = int(index)
        nodes = objects[owner]['fields']['dialogueArray']
        related = {index} | {i for i, row in enumerate(nodes) if index in row['outcome']}
        related |= {i for i in nodes[index]['outcome'] if 0 <= i < len(nodes)}
        for i in sorted(related):
            key = f'{owner}:dialogueArray[{i}]'; neighbors.add(key); context[key] = nodes[i]
    components = dict(changed=changed, conceptContext=set(findings['conceptContextIds']),
                      repetitions=set(), nativeExchange=set(), sharedRenderer=set(),
                      mandatoryRegressions=set(catalog['explicitIds']) | set(scope['excludedVisible']) |
                        {row['id'] for row in initial['records'] if row['role'] == 'localize-display'})
    repeated_source = {source_rows[key] for key in changed}
    repeated_target = {before[key]['target'] for key in changed} | {values[key] for key in changed}
    for key, row in before.items():
        if row['source'] in repeated_source or row['target'] in repeated_target or values[key] in repeated_target:
            components['repetitions'].add(key)
        consumers = bindings[key]['runtimeBindings'] if key in bindings else []
        if any(row['origin'] in neighbors for row in consumers): components['nativeExchange'].add(key)
        if any(row['renderer'] in renderers for row in consumers): components['sharedRenderer'].add(key)
        if any(row['role'] in ('speaker-header', 'choice-label') for row in consumers) or core.protected_display_values(row['source']):
            components['mandatoryRegressions'].add(key)
    closure = set().union(*components.values())
    core.require(closure <= source_rows.keys(), 'Unknown closure ID')
    ordered = lambda ids: [key for key in source_rows if key in ids]
    payloads = {'changed-ids.json': ordered(changed), 'closure-ids.json': ordered(closure),
        'components.json': {name: ordered(ids) for name, ids in components.items()},
        'review-rows.json': [{'id': key, 'source': source_rows[key], 'before': before[key]['target'], 'target': values[key]}
                             for key in ordered(closure)],
        'runtime-context.json': {'nodes': context, 'note': 'Protected original routing fields; not translated coverage.'}}
    encoded = {name: core.json_bytes(value) for name, value in payloads.items()}
    paths[str(Path(__file__).resolve().relative_to(core.PROJECT))] = core.sha(Path(__file__).read_bytes())
    manifest = dict(locale=locale, sourceFingerprint=source['fingerprint'], semanticCoverage=len(source_rows),
        changedCount=len(changed), closureCount=len(closure), inputs=paths,
        files={name: core.sha(raw) for name, raw in encoded.items()},
        status='ready for independent full-text diff review; no independent acceptance',
        selector='Changed rows, declared concept dependencies, repetitions, native predecessor/successor context, shared renderers and mandatory regressions. Newly included menus/settings and all initial fields are mandatory first full-scope review surfaces.',
        serialization='UTF-8 JSON, LF, final newline')
    output.mkdir(parents=True)
    for name, raw in encoded.items(): core.atomic_write(output / name, raw)
    core.atomic_write(output / 'manifest.json', core.json_bytes(manifest))
    return dict(coverage=len(source_rows), changed=len(changed), closure=len(closure))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cycle', required=True, type=Path)
    parser.add_argument('--locale', required=True, choices=core.LOCALES)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(build(args.cycle.resolve(), args.locale, args.output.resolve()))
