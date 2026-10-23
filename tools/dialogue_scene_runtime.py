"""Verify and temporarily install a diagnostic scene/table pair in the preview."""
from contextlib import contextmanager
from pathlib import Path
import re
import subprocess
import tempfile
from helltaker_localization import core
from tools.build_dialogue_scene_plan import build
from tools.composed_bundle_runtime import PreparedSwap, DATA


def prepare(candidate, runtime, backup):
    candidate, runtime = Path(candidate).resolve(), Path(runtime).resolve()
    core.require(runtime == core.PROJECT / 'build/ru-runtime', 'Only the approved preview may be changed')
    core.require(core.PROJECT / 'build' in candidate.parents, 'Expected a local build candidate')
    executable = str(runtime / 'helltaker_osx.app/Contents/MacOS/Helltaker')
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True).splitlines()
    core.require(not any(row == executable or row.startswith(executable + ' ') for row in processes),
                 'Preview already running')
    report = core.read_json(candidate / 'report.json')
    scene, table = report['scene'], report['table']
    core.require(re.fullmatch(r'level\d+', scene), 'Invalid native scene path')
    core.relative_path(table)
    plans = []
    for name, digest in report['inputs'].items():
        path = Path(name)
        path = (path if path.is_absolute() else core.PROJECT / path).resolve()
        core.require(core.PROJECT in path.parents, 'Input outside canonical project')
        core.require(core.sha(path.read_bytes()) == digest, 'Candidate input changed: ' + name)
        if path.name == 'review.json':
            plans.append(path.parent)
    core.require(len(plans) == 1, 'Expected one bound dialogue row plan')
    # Rebuild from the bound plan and original assets, rather than trusting a
    # self-declared object-delta report. Temporary outputs never touch the game.
    with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
        rebuilt = Path(directory) / 'verification'
        verified = build(plans[0], rebuilt)
        core.require((verified['scene'], verified['table']) == (scene, table), 'Candidate scope changed')
        names = [scene, table]
        if verified.get('fontAsset'):
            core.require(verified['fontAsset']['asset'] == 'sharedassets0.assets', 'Unexpected composed font asset')
            names.append('sharedassets0.assets')
        for name in names:
            core.require(core.checked_path(candidate, name).read_bytes() == core.checked_path(rebuilt, name).read_bytes(),
                         'Candidate differs from verified rebuild: ' + name)
    baseline = core.read_json(core.PROJECT / 'evidence/ru/launch-fixed.json')['payloadHashes']
    native = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    payload = {DATA + scene: (candidate / scene).read_bytes(), table: core.checked_path(candidate, table).read_bytes()}
    expected = {DATA + scene: native[scene]['sha256'], table: baseline[table]}
    if verified.get('fontAsset'):
        payload[DATA+'sharedassets0.assets'] = (candidate/'sharedassets0.assets').read_bytes()
        expected[DATA+'sharedassets0.assets'] = native['sharedassets0.assets']['sha256']
    return PreparedSwap(runtime, backup, payload, expected), verified


@contextmanager
def applied(swap, fail_after=None):
    """Rollback both files even when apply fails; this is not crash-atomic."""
    try:
        swap.apply(fail_after=fail_after)
        yield swap
    finally:
        core.require(swap.restore(), 'Scene/table rollback incomplete; retained backups require recovery')
