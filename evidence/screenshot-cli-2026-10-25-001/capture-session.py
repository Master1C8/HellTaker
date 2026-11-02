"""Verified locale payload in the existing preview, with bounded restoration."""
import argparse
import json
import signal
import subprocess
import time
import zipfile
import sys
import plistlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pathlib import Path

from helltaker_localization import core
from tools.composed_bundle_runtime import PreparedSwap
from tools.package_full_text_drafts import DATA, verify_locale_archive
from tools.native_capture_preflight import require_interactive_console


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('locale', choices=[x for x in core.LOCALES if x != 'en'])
    ap.add_argument('--run', required=True, type=Path)
    ap.add_argument('--allow-foreground', action='store_true')
    args = ap.parse_args()
    core.require(args.allow_foreground, 'Explicit foreground permission required before mutation')
    require_interactive_console()
    root = core.PROJECT
    run = args.run.resolve()
    core.require(root / 'evidence' in run.parents and not run.exists(), 'New project evidence directory required')
    runtime = root / 'build/ru-runtime'
    exe = runtime / 'helltaker_osx.app/Contents/MacOS/Helltaker'
    commands = subprocess.check_output(['ps', '-axo', 'command='], text=True).splitlines()
    core.require(not any(x.startswith(str(exe)) for x in commands), 'Preview already running')
    index = core.read_json(root / 'evidence/full-text-draft-delivery-index-2026-10-24-001.json')['locales'][args.locale]
    archive = root / f'dist/helltaker-6791993-text-drafts-001/Helltaker-6791993-{args.locale}-text-draft.zip'
    core.require(core.sha(archive.read_bytes()) == index['sha256'], 'Archive hash changed')
    manifest = verify_locale_archive(archive, index['nativeCandidateSha256'], index['editorialReceiptSha256'])
    baseline = core.read_json(root / 'evidence/ru/launch-fixed.json')['payloadHashes']
    native = core.read_json(root / 'evidence/unity-discovery-v2/source-files.json')
    with zipfile.ZipFile(archive) as z:
        payload = {n[8:]: z.read(n) for n in manifest['files'] if n.startswith('payload/')}
    expected = {n: native[n[len(DATA):]]['sha256'] if n.startswith(DATA) else baseline[n] for n in payload}
    # Check all prerequisites before creating evidence or changing the preview.
    for name, digest in expected.items():
        core.require(core.sha((runtime / name).read_bytes()) == digest, 'Baseline changed: ' + name)
    audio = {k: int(subprocess.check_output(['defaults','read','com.Company.ProductName',k], text=True).strip()) for k in ['musicVol','efxVol']}
    core.require(audio == {'musicVol':0,'efxVol':0}, 'Screenshot audio must be muted before launch')
    prefs_before = plistlib.loads(subprocess.check_output(['defaults','export','com.Company.ProductName','-']))
    run.mkdir(parents=True)
    core.atomic_write(run / 'preferences-before.json', core.json_bytes(prefs_before))
    swap = PreparedSwap(runtime, run / 'backup', payload, expected)
    state = dict(status='prepared', runtimeLocale=args.locale, publishingLocale=args.locale,
                 archiveSha256=index['sha256'], files=swap.receipt, restoration='pending',
                 ownerAuthorization='Owner explicitly authorized foreground capture in current chat',
                 sourceRecipeSha256=core.sha(Path(__file__).read_bytes()),
                 captureMethod='Native window-ID PNG capture and exact-PID foreground Swift helpers; per-step semantic guards; Oculix cursor incompatibility',
                 audioSettings=audio,
                 reviewedEvidenceCommitBoundary='Twelve PNGs and capture manifest first; restore preview; final visual-review result commits locale acceptance. Partial files are not accepted evidence.',
                 saveProtection='Existing unlocked chapters; native Skip Puzzle; no recruitment, settings changes or new Examtaker progress')
    def record():
        core.atomic_write(run / 'session.json', core.json_bytes(state))
    def stop(signum, frame):
        raise SystemExit('Capture worker signal ' + str(signum))
    signal.signal(signal.SIGTERM, stop)
    process = None
    record()
    try:
        swap.apply()
        with (run / 'launcher.log').open('wb') as log:
            process = subprocess.Popen([str(exe), '-show-screen-selector', '0', '-screen-fullscreen', '0',
                '-screen-width', '1280', '-screen-height', '720', '-logFile', str(run / 'unity.log')],
                cwd=runtime, stdout=log, stderr=subprocess.STDOUT)
        state.update(status='running', pid=process.pid)
        record()
        print(json.dumps(dict(pid=process.pid, locale=args.locale, run=str(run))), flush=True)
        deadline = time.monotonic() + 900
        while not (run / 'finish.json').exists():
            core.require(process.poll() is None, 'Owned preview exited with code ' + str(process.returncode) + '; stop CUA to prevent automatic relaunch')
            core.atomic_write(run / 'heartbeat.json', core.json_bytes({'pid':process.pid,'alive':True,'verifiedAtMs':int(time.time()*1000)}))
            core.require(time.monotonic() < deadline, 'Capture deadline reached')
            time.sleep(.25)
        finish = core.read_json(run / 'finish.json')
        core.require(finish.get('status') == 'captured' and finish.get('frames') == 12, 'Capture did not finish successfully: '+str(finish.get('error')))
        core.require(len(finish.get('files',{})) == 12, 'Final capture file count mismatch')
        state['status'] = 'captured-review-pending'
    except BaseException as error:
        state.update(status='failed', error=str(error))
        raise
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        state['gameStopped'] = process is None or process.poll() is not None
        state['restoration'] = 'passed' if swap.restore() else 'blocked'
        prefs_after = plistlib.loads(subprocess.check_output(['defaults','export','com.Company.ProductName','-']))
        core.atomic_write(run / 'preferences-after.json', core.json_bytes(prefs_after))
        state['preferenceChanges'] = {k: {'before':prefs_before.get(k),'after':prefs_after.get(k)} for k in set(prefs_before)|set(prefs_after) if prefs_before.get(k)!=prefs_after.get(k)}
        keys = ['musicVol','efxVol','dlcProgress','progress']
        state['protectedPreferencesUnchanged'] = all(prefs_before.get(k)==prefs_after.get(k) for k in keys)
        state['knownProgressAudioBefore'] = {k:prefs_before.get(k) for k in keys}
        state['knownProgressAudioAfter'] = {k:prefs_after.get(k) for k in keys}
        record()
        print('Restoration: ' + state['restoration'], flush=True)


if __name__ == '__main__':
    main()
