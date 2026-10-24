"""Corroborate a completed independent CLI report without claiming semantic review."""
import argparse
import json
from pathlib import Path

from helltaker_localization import core


def validate(job):
    assignment = core.read_json(job / 'assignment.json')
    state = core.read_json(job / 'job.json')
    report = core.read_json(job / 'report.json')
    expected = assignment['inputs']
    core.require(state['status'] == 'finished' and state['exitCode'] == 0,
                 'CLI did not finish successfully')
    core.require(state['assignmentSha256'] == core.sha((job / 'assignment.json').read_bytes()),
                 'Assignment receipt differs')
    core.require(state['reportSha256'] == core.sha((job / 'report.json').read_bytes()),
                 'Report receipt differs')
    core.require(report['locale'] == assignment['locale'] == state['locale'], 'Locale differs')
    core.require(report['source_fingerprint'] == expected['sourceFingerprint'], 'Source differs')
    for key in ('closureManifest', 'reviewRows', 'glossary', 'externalTarget', 'initialTarget', 'runtimeContext'):
        core.require(core.sha((core.PROJECT / expected[key]).read_bytes()) == expected[key + 'Sha256'],
                     'Current input differs: ' + key)
    for field, key in [('closure_manifest_sha256', 'closureManifestSha256'),
                       ('review_rows_sha256', 'reviewRowsSha256'), ('glossary_sha256', 'glossarySha256')]:
        core.require(report[field] == expected[key], 'Report binding differs: ' + field)
    manifest_path = core.PROJECT / expected['closureManifest']
    manifest = core.read_json(manifest_path)
    for name, digest in manifest['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Closure input differs: ' + name)
    for name, digest in manifest['files'].items():
        core.require(core.sha((manifest_path.parent / name).read_bytes()) == digest,
                     'Closure payload differs: ' + name)
    rows = core.read_json(core.PROJECT / expected['reviewRows'])
    indexes = [i for r in report['reviewed_ranges'] for i in range(r['start_index'], r['end_index'] + 1)]
    core.require(indexes == list(range(len(rows))) and report['reviewed_count'] == len(rows),
                 'Full ordered report coverage differs')
    core.require(not report['unread_ids'] and not report['needs_context'], 'Review remains incomplete')
    events = [json.loads(line) for line in (job / 'events.jsonl').read_text().splitlines()]
    commands = [e['item'] for e in events if e.get('type') == 'item.completed'
                and e.get('item', {}).get('type') == 'command_execution']
    outputs = '\n'.join(c.get('aggregated_output', '') for c in commands)
    for row in rows:
        core.require(row['id'] in outputs, 'Assigned identity absent from actual reading output')
        for field in ('source', 'target'):
            value = row[field]
            variants = (value, repr(value), repr(value)[1:-1], json.dumps(value, ensure_ascii=False))
            core.require(any(v in outputs for v in variants),
                         'Complete assigned text absent from actual reading output: ' + row['id'])
    target = core.read_json(core.PROJECT / expected['externalTarget'])['translations']
    initial = core.read_json(core.PROJECT / expected['initialTarget'])['values']
    for finding in report['findings']:
        key = finding['id']
        current = target[key]['text'] if key in target else initial[key]
        core.require(current == finding['before'], 'Finding before text differs: ' + key)
    core.require(report['status'] == ('findings' if report['findings'] else 'clean'), 'Verdict contradicts content')
    usage = state['usage']
    core.require(usage is not None, 'CLI usage unavailable')
    return {'locale': report['locale'], 'sessionId': state['sessionId'],
            'status': 'pinned inputs, report ranges and actual complete-string reading outputs corroborated',
            'reportSha256': core.sha((job / 'report.json').read_bytes()),
            'assignedRows': len(rows), 'commandCount': len(commands), 'findings': len(report['findings']),
            'model': state['configuredModel'], 'reasoning': state['configuredReasoning'],
            'usage': dict(usage, total_tokens=usage['input_tokens'] + usage['output_tokens']),
            'limits': 'Corroborates the independent CLI report; not a second semantic pass. '
                      'Findings require author adjudication. No resource, runtime or release acceptance.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job', required=True, type=Path)
    args = parser.parse_args()
    result = validate(args.job)
    core.atomic_write(args.job / 'coordinator-validation.json', core.json_bytes(result))
    print({k: result[k] for k in ('locale', 'assignedRows', 'findings', 'usage')})
