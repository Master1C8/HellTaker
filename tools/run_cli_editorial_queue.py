"""Drain an explicitly prepared local CLI review list with at most three live jobs.

Never retries submissions, kills reviewers, or changes their pinned launch helper.
Existing running receipts retain ownership even when their observer is elsewhere.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

from helltaker_localization import core


def reconciled_job_state(path):
    current = core.read_json(path)
    if current['status'] not in ('running', 'preparing'):
        return current
    try:
        os.kill(current.get('pid', current['parentPid']), 0)
        return current
    except ProcessLookupError:
        # The CLI can exit between our receipt read and PID check. Its owning
        # wrapper still needs to flush report usage and the final receipt.
        current = core.read_json(path)
        if current['status'] not in ('running', 'preparing'):
            return current
        try:
            os.kill(current['parentPid'], 0)
            return current
        except ProcessLookupError:
            time.sleep(0.2)
            current = core.read_json(path)
            core.require(current['status'] not in ('running', 'preparing'),
                         'Lost CLI and wrapper PIDs; reconcile existing submission: ' + str(path.parent))
            return current


def run(resume=False):
    root = core.PROJECT
    receipt = root / 'evidence/cli-editorial-review-001/queue-job.json'
    prior = None
    if receipt.exists():
        core.require(resume, 'Existing queue submission must be reconciled')
        prior = core.read_json(receipt)
        try:
            os.kill(prior['pid'], 0)
        except ProcessLookupError:
            pass
        else:
            raise core.LocalizationError('Existing queue owner is still live')
        archive = receipt.with_name('queue-job-before-resume-001.json')
        core.require(not archive.exists(), 'Existing resume needs reconciliation')
        archive.write_bytes(receipt.read_bytes())
    else:
        core.require(not resume, 'No prior queue to resume')
    initial = ['fr', 'tr', 'pl']
    remaining = ['zh-TW', 'it', 'th', 'vi', 'uk', 'ar', 'cs', 'hu', 'nl', 'fa', 'ro',
                 'hi', 'fil', 'el', 'bg', 'sr', 'sw', 'he']
    jobs = [root / 'evidence/cli-editorial-review-001' / l for l in initial]
    jobs += [root / 'evidence/cli-editorial-review-002' / l for l in ['id', 'zh']]
    jobs += [root / 'evidence/cli-editorial-review-002' / l for l in ['fr', 'ko', 'pl']]
    jobs += [root / 'evidence/cli-editorial-review-001' / l for l in remaining]
    launcher = root / 'tools/run_cli_editorial_review.py'
    launcher_hash = core.sha(launcher.read_bytes())
    children = {}
    state = {'status': 'running', 'pid': os.getpid(), 'jobs': [str(p.relative_to(root)) for p in jobs],
             'limit': 3, 'launcherSha256': launcher_hash, 'failures': [],
             'policy': 'Prepared owner-authorized CLI reviews only. No retries or process termination.'}
    if prior:
        state['resumedFrom'] = {'pid': prior['pid'], 'receipt': 'queue-job-before-resume-001.json',
                                'reason': 'Completed original jobs reconciled; repair exit-before-final-receipt race.'}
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
            current = reconciled_job_state(path)
            if current['status'] in ('running', 'preparing'):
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    run(parser.parse_args().resume)
