"""Drain an explicitly prepared local CLI review list with at most three live jobs.

Never retries submissions, kills reviewers, or changes their pinned launch helper.
Existing running receipts retain ownership even when their observer is elsewhere.
"""
import os
from pathlib import Path
import subprocess
import sys
import time

from helltaker_localization import core


def run():
    root = core.PROJECT
    receipt = root / 'evidence/cli-editorial-review-001/queue-job.json'
    core.require(not receipt.exists(), 'Existing queue submission must be reconciled')
    initial = ['fr', 'tr', 'pl']
    remaining = ['zh-TW', 'it', 'th', 'vi', 'uk', 'ar', 'cs', 'hu', 'nl', 'fa', 'ro',
                 'hi', 'fil', 'el', 'bg', 'sr', 'sw', 'he']
    jobs = [root / 'evidence/cli-editorial-review-001' / l for l in initial]
    jobs += [root / 'evidence/cli-editorial-review-002' / l for l in ['id', 'zh']]
    jobs += [root / 'evidence/cli-editorial-review-001' / l for l in remaining]
    launcher = root / 'tools/run_cli_editorial_review.py'
    launcher_hash = core.sha(launcher.read_bytes())
    children = {}
    state = {'status': 'running', 'pid': os.getpid(), 'jobs': [str(p.relative_to(root)) for p in jobs],
             'limit': 3, 'launcherSha256': launcher_hash, 'failures': [],
             'policy': 'Prepared owner-authorized CLI reviews only. No retries or process termination.'}
    core.atomic_write(receipt, core.json_bytes(state))
    while True:
        active, pending, finished, failures = [], [], [], []
        for job in jobs:
            path = job / 'job.json'
            if not path.exists():
                if str(job) not in children:
                    pending.append(job)
                else:
                    child = children[str(job)]
                    core.require(child.poll() is None, 'Launched reviewer exited without a receipt: ' + str(job))
                    active.append(job)
                continue
            current = core.read_json(path)
            if current['status'] in ('running', 'preparing'):
                pid = current.get('pid', current['parentPid'])
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    raise core.LocalizationError('Lost reviewer PID; reconcile existing submission: ' + str(job))
                active.append(job)
            elif current['status'] == 'finished':
                finished.append(job)
            else:
                failures.append(job)
        core.require(len(active) <= 3, 'Unexpected live reviewer count')
        state.update(active=[str(p.relative_to(root)) for p in active],
                     pending=[str(p.relative_to(root)) for p in pending],
                     finished=[str(p.relative_to(root)) for p in finished],
                     failures=[str(p.relative_to(root)) for p in failures])
        core.atomic_write(receipt, core.json_bytes(state))
        if not active and not pending:
            state['status'] = 'finished-with-failures' if failures else 'finished'
            core.atomic_write(receipt, core.json_bytes(state))
            print({'status': state['status'], 'finished': len(finished), 'failures': len(failures)}, flush=True)
            return
        for job in pending[:3 - len(active)]:
            core.require(core.sha(launcher.read_bytes()) == launcher_hash, 'Launch helper changed while queue active')
            core.require(not (job / 'job.json').exists(), 'Submission appeared before dispatch')
            with (job / 'queue-observer.log').open('x') as log:
                child = subprocess.Popen([sys.executable, '-m', 'tools.run_cli_editorial_review', '--job', str(job)],
                                         cwd=root, stdout=log, stderr=subprocess.STDOUT)
            children[str(job)] = child
        time.sleep(3)


if __name__ == '__main__':
    run()
