"""Verify a complete dialogue candidate and prepare reversible preview writes."""
from pathlib import Path
import subprocess
import tempfile
from helltaker_localization import core
from tools.build_dialogue_corpus_candidate import build
from tools.composed_bundle_runtime import PreparedSwap, DATA


def verify(candidate):
    candidate = Path(candidate).resolve()
    core.require(core.PROJECT / 'build' in candidate.parents, 'Expected a project build candidate')
    report = core.read_json(candidate / 'candidate.json')
    plans = []
    for name, digest in report['inputs'].items():
        path = core.checked_path(core.PROJECT, name)
        core.require(core.sha(path.read_bytes()) == digest, 'Candidate input changed: ' + name)
        if path.name == 'layout.json':
            plans.append(path.parent)
    shaped = report.get('locale') == 'he' and 'compilation' in report
    original_font = report.get('locale') in ('fr', 'es', 'es-419', 'de', 'it', 'pt-BR', 'nl', 'pl', 'cs', 'ro', 'hu', 'tr') and report.get('adapter') == 'original-font-latin-v1'
    if original_font:
        from tools.build_original_font_dialogue import build as build_original_font
        layout_name, pack_name = report['layoutPlan'], report['tablePack']
        core.require(layout_name in report['inputs'] and pack_name + '/pack.json' in report['inputs'],
                     'Original-font layout and pack must be bound inputs')
        original_layout = core.checked_path(core.PROJECT, layout_name)
        original_pack = core.checked_path(core.PROJECT, pack_name)
    elif shaped:
        from tools.build_shaped_dialogue_corpus import build as build_shaped
        corpora = [core.checked_path(core.PROJECT, name) for name in report['inputs']
                   if Path(name).name == 'dialogue-translation.json']
        packs = [core.checked_path(core.PROJECT, name).parent for name in report['inputs']
                 if Path(name).name == 'pack.json']
        core.require(len(corpora) == len(packs) == 1 and not plans, 'Expected one shaped corpus and pack')
    else:
        core.require(len(plans) == 1, 'Expected one complete layout plan')
    with tempfile.TemporaryDirectory(dir=core.PROJECT / 'build') as directory:
        rebuilt = Path(directory) / 'verified'
        if original_font:
            build_original_font(original_layout, original_pack, rebuilt)
        elif shaped:
            build_shaped(corpora[0], packs[0], rebuilt)
        else:
            build(plans[0], rebuilt)
        expected = core.read_json(rebuilt / 'candidate.json')
        core.require(report == expected, 'Candidate report differs from verified rebuild')
        if shaped:
            core.require((candidate / 'font.ttf').read_bytes() == (rebuilt / 'font.ttf').read_bytes(),
                         'Candidate review font differs from verified rebuild')
        actual_paths = {str(p.relative_to(candidate / 'files')) for p in (candidate / 'files').rglob('*') if p.is_file()}
        core.require(actual_paths == set(expected['files']), 'Candidate file inventory differs')
        for name in expected['files']:
            core.require(core.checked_path(candidate / 'files', name).read_bytes() ==
                         core.checked_path(rebuilt / 'files', name).read_bytes(),
                         'Candidate payload differs from verified rebuild: ' + name)
    return report


def prepare(candidate, runtime, backup):
    candidate, runtime = Path(candidate).resolve(), Path(runtime).resolve()
    core.require(runtime == core.PROJECT / 'build/ru-runtime', 'Only the approved preview may be changed')
    executable = str(runtime / 'helltaker_osx.app/Contents/MacOS/Helltaker')
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True).splitlines()
    core.require(not any(row == executable or row.startswith(executable + ' ') for row in processes),
                 'Preview already running')
    report = verify(candidate)
    baseline = core.read_json(core.PROJECT / 'evidence/ru/launch-fixed.json')['payloadHashes']
    native = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    for name, row in native.items():
        core.require(core.sha(core.checked_path(runtime, DATA + name).read_bytes()) == row['sha256'],
                     'Preview native baseline changed: ' + name)
    for name, digest in baseline.items():
        core.require(core.sha(core.checked_path(runtime, name).read_bytes()) == digest,
                     'Preview table baseline changed: ' + name)
    payload, expected = {}, {}
    for name in report['files']:
        destination = name if name in baseline else DATA + name
        payload[destination] = core.checked_path(candidate / 'files', name).read_bytes()
        expected[destination] = baseline[name] if name in baseline else native[name]['sha256']
    swap = PreparedSwap(runtime, backup, payload, expected)
    verification = {'kind': 'draft', 'scope': 'complete '+report['locale']+' dialogue candidate',
                    'candidateSha256': core.sha((candidate / 'candidate.json').read_bytes()),
                    'verifiedPayloadFiles': len(payload), 'counts': report['counts'],
                    'verifierSha256': core.sha(Path(__file__).read_bytes()),
                    'restorationBoundary': 'Per-file atomic writes with rollback on handled failure; not crash-atomic.'}
    return swap, verification
