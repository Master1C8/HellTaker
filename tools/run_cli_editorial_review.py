"""Run one authorized, fresh read-only Codex CLI review with durable receipts.

Never re-submit an existing job directory. Reconcile its process/events first;
an observer timeout is not evidence that the CLI request stopped.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess

from helltaker_localization import core


def now():
    return datetime.now(timezone.utc).isoformat()


def run(job):
    job = job.resolve()
    core.require(core.PROJECT in job.parents, 'Review evidence belongs in the canonical project')
    receipt = job / 'job.json'
    core.require(not receipt.exists(), 'Existing submission: reconcile it instead of resubmitting')
    assignment = core.read_json(job / 'assignment.json')
    expected = assignment['inputs']
    locale = assignment['locale']
    core.require(locale in core.LOCALES and locale != 'en', 'Explicit target locale required')
    pairs = [('glossary', 'glossarySha256'), ('closureManifest', 'closureManifestSha256'),
             ('reviewRows', 'reviewRowsSha256'), ('runtimeContext', 'runtimeContextSha256'),
             ('externalTarget', 'externalTargetSha256'), ('initialTarget', 'initialTargetSha256')]
    for path_key, hash_key in pairs:
        core.require(core.sha(core.checked_path(core.PROJECT, expected[path_key]).read_bytes()) == expected[hash_key],
                     'Assignment input changed: ' + path_key)
    manifest = core.read_json(core.PROJECT / expected['closureManifest'])
    for name, digest in manifest['inputs'].items():
        core.require(core.sha(core.checked_path(core.PROJECT, name).read_bytes()) == digest,
                     'Closure dependency changed: ' + name)
    for name, digest in manifest['files'].items():
        path = (core.PROJECT / expected['closureManifest']).parent / name
        core.require(core.sha(path.read_bytes()) == digest, 'Closure payload changed: ' + name)
    prompt = job / 'prompt.txt'
    schema = job.parent / 'schema.json'
    core.require(core.sha(prompt.read_bytes()) == assignment['promptSha256'], 'Prompt changed')
    core.require(core.sha(schema.read_bytes()) == assignment['schemaSha256'], 'Schema changed')
    executable = shutil.which('codex')
    core.require(executable is not None, 'Codex CLI unavailable')
    args = [executable, 'exec', '-C', str(core.PROJECT), '--sandbox', 'read-only',
            '-c', 'approval_policy="never"', '--disable', 'multi_agent',
            '--disable', 'apps', '--disable', 'browser_use', '--disable', 'computer_use',
            '--ephemeral', '--json', '--color', 'never',
            '--output-schema', str(schema), '--output-last-message', str(job / 'report.json'), '-']
    state = {'locale': locale, 'status': 'preparing', 'createdAt': now(), 'parentPid': os.getpid(),
             'freshSession': True, 'inheritedHistory': False, 'subagentsAllowed': False,
             'configuredModel': assignment['configuredModel'],
             'configuredReasoning': assignment['configuredReasoning'],
             'command': args, 'assignmentSha256': core.sha((job / 'assignment.json').read_bytes()),
             'launcherSha256': core.sha(Path(__file__).read_bytes()), 'usage': None, 'sessionId': None}
    core.atomic_write(receipt, core.json_bytes(state))
    with (job / 'stderr.log').open('w') as stderr, (job / 'events.jsonl').open('w') as events:
        try:
            proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=stderr, text=True, cwd=core.PROJECT)
        except OSError as error:
            state.update(status='failed-before-spawn', endedAt=now(), error=str(error))
            core.atomic_write(receipt, core.json_bytes(state))
            raise
        state.update(status='running', pid=proc.pid, startedAt=now())
        core.atomic_write(receipt, core.json_bytes(state))
        proc.stdin.write(prompt.read_text())
        proc.stdin.close()
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                event = {'type': 'non-json-cli-output', 'text': line.rstrip()}
            if event.get('item', {}).get('type') == 'reasoning':
                event['item'] = {'id': event['item'].get('id'), 'type': 'reasoning',
                                 'content': '[Reasoning omitted from the operational log]'}
            events.write(json.dumps(event, ensure_ascii=False) + '\n')
            events.flush()
            if event.get('type') == 'thread.started':
                state['sessionId'] = event.get('thread_id')
            if event.get('type') == 'turn.completed':
                state['usage'] = event.get('usage')
            if event.get('type') in ('thread.started', 'turn.completed', 'turn.failed'):
                core.atomic_write(receipt, core.json_bytes(state))
        code = proc.wait()
    state.update(status='finished' if code == 0 else 'failed', exitCode=code, endedAt=now())
    if (job / 'report.json').exists():
        state['reportSha256'] = core.sha((job / 'report.json').read_bytes())
    core.atomic_write(receipt, core.json_bytes(state))
    print({key: state[key] for key in ('locale', 'status', 'sessionId', 'usage')}, flush=True)
    return code


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job', required=True, type=Path)
    args = parser.parse_args()
    raise SystemExit(run(args.job))
