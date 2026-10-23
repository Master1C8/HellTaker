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
    prior_pending = set()
    for binding in findings.get('priorReviewBindings', []):
        manifest_path = core.checked_path(core.PROJECT, binding['closureManifest'])
        review_path = core.checked_path(core.PROJECT, binding['semanticReview'])
        snapshot_path = core.checked_path(core.PROJECT, binding['translationSnapshot'])
        for path, field in [(manifest_path, 'closureManifestSha256'),
                            (review_path, 'semanticReviewSha256'),
                            (snapshot_path, 'translationSnapshotSha256')]:
            core.require(core.sha(path.read_bytes()) == binding[field], 'Prior review binding changed: ' + field)
        prior, review, snapshot = read(manifest_path), read(review_path), read(snapshot_path)
        snapshot_hash = core.sha(snapshot_path.read_bytes())
        core.require(prior['locale'] == review['locale'] == snapshot['locale'] == locale and
                     prior['sourceFingerprint'] == snapshot['sourceFingerprint'] == source['fingerprint'],
                     'Prior review locale/source mismatch')
        legacy = 'finalTranslationSha256' not in review
        final_hash = (review.get('finalInputs', {}).get(f'translations/{locale}/translation.json')
                      if legacy else review['finalTranslationSha256'])
        core.require(final_hash == snapshot_hash and
                     snapshot['glossarySha256'] == target['glossarySha256'], 'Prior reviewed artifact mismatch')
        prior_ids = set(snapshot['translations'])
        if legacy:
            # Older complete reviews bind the full pre-correction rows and exact
            # final inputs instead of repeating every reviewed ID in the report.
            # Prove that chain, including the complete correction delta.
            rows_path = core.checked_path(core.PROJECT, binding['reviewedRows'])
            findings_path = core.checked_path(core.PROJECT, binding['reviewFindings'])
            wording_path = core.checked_path(core.PROJECT, binding['wordingSnapshot'])
            core.require(core.sha(rows_path.read_bytes()) == review['reviewedRowsSha256'] ==
                         prior['inputs'].get(binding['reviewedRows']) and
                         core.sha(findings_path.read_bytes()) == review['findingsSha256'] ==
                         prior['inputs'].get(binding['reviewFindings']), 'Legacy semantic evidence changed')
            prior_rows, prior_findings = read(rows_path), read(findings_path)
            reviewed = {row['id']: row for row in prior_rows}
            core.require(len(reviewed) == len(prior_rows) and set(reviewed) == prior_ids,
                         'Legacy semantic coverage incomplete')
            core.require(all(row['source'] == source['records'][key]['text'] and
                             row['sourceSha256'] == source['records'][key]['sourceSha256']
                             for key, row in reviewed.items()), 'Legacy reviewed source differs')
            edits = prior_findings['findings']
            changed_prior = {key for key in prior_ids if reviewed[key]['target'] != snapshot['translations'][key]['text']}
            core.require(changed_prior == {row['id'] for row in edits} and
                         len(edits) == len(changed_prior) == review['correctedCount'] == prior['changedCount'] and
                         prior_findings['reviewedCount'] == len(prior_ids) and
                         prior_findings['reviewedRowsSha256'] == review['reviewedRowsSha256'],
                         'Legacy correction coverage differs')
            core.require(all(row['before'] == reviewed[row['id']]['target'] and
                             row['after'] == snapshot['translations'][row['id']]['text'] and
                             row['source'] == source['records'][row['id']]['text'] and
                             bool(row['reason'].strip()) for row in edits), 'Legacy correction delta differs')
            core.require(review['closure'] == binding['closureManifest'] and
                         review['closureCount'] == prior['closureCount'], 'Legacy closure version differs')
            core.require(core.sha(wording_path.read_bytes()) == binding['wordingSnapshotSha256'] ==
                         review['finalInputs'][f'translations/{locale}/wording.json'],
                         'Legacy reviewed wording snapshot changed')
            read(wording_path)
            for name, digest in review['finalInputs'].items():
                if name in (f'translations/{locale}/translation.json', f'translations/{locale}/wording.json'):
                    continue
                path = core.checked_path(core.PROJECT, name)
                core.require(core.sha(path.read_bytes()) == digest, 'Legacy final dependency changed: ' + name)
                paths[name] = digest
            reviewed_ids = set(reviewed)
        else:
            reviewed_ids = set(review['reviewedIds'])
            core.require(len(review['reviewedIds']) == len(reviewed_ids), 'Duplicate prior semantic ID')
        core.require(prior_ids == set(scope['included']) == reviewed_ids and
                     review['reviewedCount'] == len(prior_ids), 'Prior dialogue semantic coverage incomplete')
        for key, row in snapshot['translations'].items():
            core.require(row['sourceSha256'] == source['records'][key]['sourceSha256'] and
                         row['text'] == before[key]['target'], 'Prior reviewed wording differs from baseline: ' + key)
        for name, digest in prior['inputs'].items():
            if name == f'translations/{locale}/translation.json':
                core.require(digest == snapshot_hash, 'Prior closure target version differs')
            else:
                path = core.checked_path(core.PROJECT, name)
                core.require(core.sha(path.read_bytes()) == digest, 'Prior closure dependency changed: ' + name)
                paths[name] = digest
        for name, digest in prior['files'].items():
            path = core.checked_path(manifest_path.parent, name)
            core.require(core.sha(path.read_bytes()) == digest, 'Prior closure file changed: ' + name)
            paths[str(path.relative_to(core.PROJECT))] = digest
        pending = read(manifest_path.parent / 'closure-ids.json')
        core.require(len(pending) == len(set(pending)) == prior['closureCount'] and
                     set(pending) <= prior_ids, 'Prior pending closure coverage differs')
        prior_pending.update(pending)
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
    if findings.get('priorReviewBindings'):
        components['pendingPriorReview'] = prior_pending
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
        selector='Changed rows, declared concept dependencies, repetitions, native predecessor/successor context, shared renderers and mandatory regressions. Newly included menus/settings and all initial fields are mandatory first full-scope review surfaces. Any inherited pending dialogue closure requires an unchanged, hash-bound complete semantic review and an archived target snapshot matching the baseline.',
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
