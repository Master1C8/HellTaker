"""Select a correction review from immutable full closures and prior CLI evidence."""
import argparse
from pathlib import Path

from helltaker_localization import core


def build(cycle, locale, output):
    core.require(not output.exists(), 'Choose a new immutable delta output')
    prior = core.read_json(cycle / 'prior-review-bindings.json')
    for key in ('closureManifest', 'independentReport', 'translationSnapshot', 'wordingSnapshot'):
        core.require(core.sha(Path(prior[key]).read_bytes()) == prior[key + 'Sha256'],
                     'Prior evidence changed: ' + key)
    previous_path = Path(prior['closureManifest'])
    previous = core.read_json(previous_path)
    old_rows = core.read_json(previous_path.parent / 'review-rows.json')
    old_ids = core.read_json(previous_path.parent / 'closure-ids.json')
    report = core.read_json(prior['independentReport'])
    core.require(report['locale'] == locale and not report['unread_ids'] and not report['needs_context'],
                 'Prior independent review is incomplete')
    ranges = [i for r in report['reviewed_ranges'] for i in range(r['start_index'], r['end_index'] + 1)]
    core.require(ranges == list(range(len(old_rows))) and report['reviewed_count'] == len(old_rows),
                 'Prior report coverage differs')
    core.require(report['closure_manifest_sha256'] == prior['closureManifestSha256'] and
                 report['review_rows_sha256'] == core.sha((previous_path.parent / 'review-rows.json').read_bytes()),
                 'Prior report version differs')
    core.require(previous['inputs'][f'translations/{locale}/translation.json'] ==
                 prior['translationSnapshotSha256'], 'Prior target snapshot differs')
    # A changed current target must not erase proof of the previous input.
    for name, digest in previous['inputs'].items():
        if name == f'translations/{locale}/translation.json':
            continue
        core.require(core.sha(Path(name).read_bytes()) == digest, 'Prior shared evidence changed: ' + name)
    for name, digest in previous['files'].items():
        core.require(core.sha((previous_path.parent / name).read_bytes()) == digest,
                     'Prior closure payload changed')
    full_path = cycle / 'closure/manifest.json'
    full = core.read_json(full_path)
    for name, digest in full['inputs'].items():
        core.require(core.sha(Path(name).read_bytes()) == digest, 'Current closure input differs')
    for name, digest in full['files'].items():
        core.require(core.sha((full_path.parent / name).read_bytes()) == digest, 'Current closure payload differs')
    rows = core.read_json(full_path.parent / 'review-rows.json')
    ids = [r['id'] for r in rows]
    changed = core.read_json(full_path.parent / 'changed-ids.json')
    source = core.read_json(core.SOURCE)['records']
    snapshot = core.read_json(prior['translationSnapshot'])['translations']
    current = core.read_json(f'translations/{locale}/translation.json')['translations']
    core.require({i for i in current if current[i] != snapshot[i]} == set(changed), 'Target delta differs')
    core.require(set(changed) == {r['id'] for r in report['findings']}, 'Adjudicated finding set differs')
    # Invalidate only complete changed runtime blocks and immediately adjacent dialogue units.
    bindings = core.read_json('evidence/display-consumer-bindings-04.json')
    invalidated = set()
    for block in bindings['dialogueBlocks']:
        members = {i for i in block['sourceIdsInOrder'] if i in current}
        if members & set(changed):
            invalidated.update(members)
    for key in changed:
        record = source[key]
        invalidated.update(i for i in ids if i in source and source[i]['path'] == record['path']
                           and abs(source[i]['line'] - record['line']) <= 1)
    added = set(ids) - set(old_ids)
    removed = set(old_ids) - set(ids)
    selected = set(changed) | added | invalidated
    core.require(selected <= set(ids), 'Delta selector escaped current closure')
    delta_rows = [r for r in rows if r['id'] in selected]
    components = {'corrected': changed, 'newDependencies': [i for i in ids if i in added],
                  'explicitlyInvalidated': [i for i in ids if i in invalidated],
                  'removedDependencies': [i for i in old_ids if i in removed],
                  'retainedUnchanged': [i for i in ids if i not in selected],
                  'regressions': 'Full catalog remains pinned and must be checked; unchanged reviewed units '
                                 'retain prior evidence. Delta review is not an automatic full reread.',
                  'invalidationReason': 'Changed complete runtime blocks and immediate source neighbors; '
                                        'new dependencies derive from reconciled current full closure.'}
    payloads = {'changed-ids.json': changed, 'closure-ids.json': ids,
                'review-ids.json': [r['id'] for r in delta_rows], 'review-rows.json': delta_rows,
                'components.json': components,
                'runtime-context.json': core.read_json(full_path.parent / 'runtime-context.json')}
    output.mkdir(parents=True)
    files = {}
    for name, value in payloads.items():
        data = core.json_bytes(value)
        core.atomic_write(output / name, data)
        files[name] = core.sha(data)
    inputs = dict(full['inputs'])
    for path in [full_path, cycle / 'prior-review-bindings.json', previous_path,
                 Path(prior['independentReport']), Path(prior['translationSnapshot']),
                 Path(prior['wordingSnapshot']), Path(__file__)]:
        inputs[str(path.resolve().relative_to(core.PROJECT))] = core.sha(path.read_bytes())
    manifest = {'locale': locale, 'sourceFingerprint': full['sourceFingerprint'],
                'status': 'Independent correction delta pending; prior unchanged evidence retained',
                'inputs': inputs, 'files': files, 'changedCount': len(changed), 'closureCount': len(ids),
                'deltaReviewCount': len(delta_rows), 'previousClosureCount': len(old_ids),
                'algorithm': 'corrected + current-minus-previous closure + explicitly invalidated IDs',
                'serialization': 'UTF-8 JSON, LF, final newline'}
    core.atomic_write(output / 'manifest.json', core.json_bytes(manifest))
    return {k: manifest[k] for k in ('locale', 'changedCount', 'closureCount', 'deltaReviewCount')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cycle', required=True, type=Path)
    parser.add_argument('--locale', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(build(args.cycle, args.locale, args.output))
