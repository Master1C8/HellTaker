"""Bounded native review: one hash-bound, visually reviewed action at a time."""
import json
import subprocess
import time
from PIL import Image, ImageChops
from helltaker_localization import core
from tools.probe_opening_guard import compare


def review_session(run, process, capture, helper):
    deadline = time.monotonic() + 900
    step = 1
    while time.monotonic() < deadline:
        core.require(process.poll() is None, 'Review process exited')
        command = run / f'command-{step:02}.json'
        if not command.exists():
            time.sleep(.3)
            continue
        request = core.read_json(command)
        if request.get('action') == 'finish':
            return
        core.require(request.get('action') in ('return', 'escape', 'down', 'right'), 'Unsupported review action')
        core.require(bool(request.get('observedState')), 'Visual state review required')
        reference = core.checked_path(run, request['reference'])
        core.require(core.sha(reference.read_bytes()) == request['sha256'], 'Reviewed frame changed')
        fresh = run / f'before-{step:02}.png'
        capture(fresh)
        core.require(bool(request.get('crops')), 'Reviewed stable marker required')
        with Image.open(reference) as expected, Image.open(fresh) as actual:
            tolerance = request.get('verticalTolerance', 0)
            core.require(type(tolerance) is int and 0 <= tolerance <= 8, 'Invalid marker alignment bound')
            matches = []
            for shift in range(-tolerance, tolerance+1):
                try:
                    errors = [compare(actual, ImageChops.offset(expected, 0, shift), tuple(crop)) for crop in request['crops']]
                    matches.append((sum(errors), shift, errors))
                except ValueError:
                    pass
            core.require(bool(matches), 'Reviewed marker mismatch within bounded vertical alignment')
            _, shift, errors = min(matches)
        receipt = run / f'action-guard-{step:02}.json'
        receipt.write_bytes(core.json_bytes(dict(status='passed', pid=process.pid,
            stateKey='review-'+request['action'], referenceSha256=request['sha256'],
            frameSha256=core.sha(fresh.read_bytes()), observedState=request['observedState'], verticalAlignment=shift, cropErrors=errors)))
        with (run / f'action-{step:02}.json').open('w') as output:
            subprocess.run([str(helper), str(process.pid), str(receipt)], check=True, stdout=output, timeout=45)
        time.sleep(3)
        capture(run / f'after-{step:02}.png')
        step += 1
    raise RuntimeError('Review session deadline expired; restoring preview')
