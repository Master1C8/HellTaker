"""Package all 30 verified static drafts without installing or launching anything."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import zipfile

from helltaker_localization import core

DATA = 'helltaker_osx.app/Contents/Resources/Data/'
FORMAT = 'helltaker-full-text-static-draft-archive-v1'


def archive_path(name):
    path = PurePosixPath(name)
    core.require(isinstance(name, str) and name and '\\' not in name and
                 not path.is_absolute() and str(path) == name and
                 all(part not in ('', '.', '..') for part in name.split('/')),
                 'Unsafe ZIP member path: ' + str(name))
    return path


def content(value):
    return value.read_bytes() if isinstance(value, Path) else value


def write_zip(path, entries):
    """Publish exclusively after a complete temporary archive passes CRC checks."""
    core.require(not path.exists(), 'Archive already exists; reconcile before rebuilding')
    for name in entries:
        archive_path(name)
    temporary = path.with_name('.' + path.name + '.tmp')
    core.require(not temporary.exists(), 'Existing temporary archive needs reconciliation')
    owned = False
    try:
        with temporary.open('xb') as stream:
            owned = True
            with zipfile.ZipFile(stream, 'w') as archive:
                for name, value in sorted(entries.items()):
                    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = (stat.S_IFREG | 0o644) << 16
                    info.compress_type = zipfile.ZIP_STORED if name.endswith('.zip') else zipfile.ZIP_DEFLATED
                    archive.writestr(info, content(value), compresslevel=9)
        with zipfile.ZipFile(temporary) as archive:
            core.require(archive.testzip() is None, 'Temporary archive CRC failure')
        # A concurrent destination cannot be silently overwritten.
        os.link(temporary, path)
        temporary.unlink()
    except BaseException:
        if owned and temporary.exists():
            temporary.unlink()
        raise


def verify_locale_archive(path, expected_candidate_sha256=None, expected_editorial_sha256=None):
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        core.require(len(names) == len(set(names)), 'Duplicate ZIP member')
        for info in infos:
            archive_path(info.filename)
            core.require(stat.S_IFMT(info.external_attr >> 16) == stat.S_IFREG, 'ZIP member is not a regular file')
        manifest = json.loads(archive.read('manifest.json'), object_pairs_hook=core.unique_pairs)
        locale = manifest['locale']
        core.require(manifest['format'] == FORMAT and locale in core.LOCALES and locale != 'en'
                     and manifest['kind'] == 'draft' and manifest['releaseReady'] is False,
                     'Wrong locale archive format or acceptance state')
        core.require(set(names) == set(manifest['files']) | {'manifest.json'}, 'ZIP member inventory differs')
        for name, row in manifest['files'].items():
            data = archive.read(name)
            core.require(core.sha(data) == row['sha256'] and len(data) == row['bytes'], 'ZIP member hash differs: ' + name)
        candidate_bytes = archive.read('metadata/native-candidate.json')
        editorial_bytes = archive.read('metadata/editorial.json')
        if expected_candidate_sha256 is not None:
            core.require(core.sha(candidate_bytes) == expected_candidate_sha256, 'Native candidate differs from trusted state')
        if expected_editorial_sha256 is not None:
            core.require(core.sha(editorial_bytes) == expected_editorial_sha256, 'Editorial receipt differs from trusted state')
        candidate = json.loads(candidate_bytes, object_pairs_hook=core.unique_pairs)
        editorial = json.loads(editorial_bytes, object_pairs_hook=core.unique_pairs)
        core.require(candidate['locale'] == editorial['locale'] == locale and candidate['releaseReady'] is False,
                     'Embedded candidate identity differs')
        logical = archive.read('logical/translation.json')
        initial = archive.read('logical/initial-translation.json')
        glossary = archive.read('logical/glossary.json')
        core.require(core.sha(logical) == editorial['externalTargetSha256'] and
                     core.sha(initial) == editorial['initialTargetSha256'] and
                     core.sha(glossary) == editorial['glossarySha256'], 'Logical editorial input differs')
        core.require(core.sha(archive.read('metadata/independent-final.json')) == editorial['finalIndependentReportSha256'],
                     'Independent report differs')
        independent = json.loads(archive.read('metadata/independent-final.json'))
        core.require(independent['status'] == 'clean' and not independent['findings'] and
                     not independent['unread_ids'] and not independent['needs_context'], 'Independent review is incomplete')
        source = core.read_json(core.SOURCE)
        expected = {}
        for name, row in candidate['files'].items():
            destination = name if name in source['files'] else DATA + name
            expected['payload/' + destination] = row['sha256']
        if 'sharedassets0.assets' not in candidate['files']:
            baseline = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
            expected['payload/' + DATA + 'sharedassets0.assets'] = baseline['sharedassets0.assets']['sha256']
        payload = {n for n in names if n.startswith('payload/')}
        core.require(payload == set(expected) and len(payload) == 79, 'Incomplete or extra game-relative payload')
        for name, digest in expected.items():
            core.require(core.sha(archive.read(name)) == digest, 'Payload differs from embedded native candidate')
        core.require(archive.testzip() is None, 'Archive CRC failure')
    return manifest


def committed_revision(paths):
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=core.PROJECT, text=True).strip()
    core.require(branch == 'main', 'Canonical main checkout required')
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=core.PROJECT, text=True).strip()
    for path in sorted(set(paths)):
        relative = str(path.resolve().relative_to(core.PROJECT))
        committed = subprocess.run(['git', 'show', revision + ':' + relative], cwd=core.PROJECT,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        core.require(committed.returncode == 0 and committed.stdout == path.read_bytes(),
                     'Commit verified package source before archiving: ' + relative)
    return revision


def build(state_path, data_root, output):
    state_path, output, data_root = state_path.resolve(), output.resolve(), data_root.resolve()
    core.require(not output.exists() and core.PROJECT / 'dist' in output.parents, 'Choose a new project dist directory')
    state = core.read_json(state_path)
    core.require(set(state['locales']) == set(core.LOCALES) - {'en'}, 'All 30 current locales required')
    native_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    native = core.read_json(native_path)
    original_font = data_root / 'sharedassets0.assets'
    core.require(core.sha(original_font.read_bytes()) == native['sharedassets0.assets']['sha256'], 'Original font restoration source changed')
    code_paths = {Path(__file__).resolve(), core.PROJECT / 'helltaker_localization/core.py', state_path}
    for locale, entry in state['locales'].items():
        candidate_dir = core.PROJECT / entry['candidate']
        report = core.read_json(candidate_dir / 'candidate.json')
        core.require(core.sha((candidate_dir / 'candidate.json').read_bytes()) == entry['candidateManifestSha256'], 'Candidate state changed')
        for name, digest in report['inputs'].items():
            path = core.PROJECT / name
            core.require(core.sha(path.read_bytes()) == digest, 'Candidate input changed: ' + name)
            if path.suffix == '.py':
                code_paths.add(path)
        for key in ('externalTarget', 'initialTarget', 'glossary', 'editorial'):
            code_paths.add(core.PROJECT / entry[key])
    revision = committed_revision(code_paths)
    output.mkdir(parents=True)
    results, shared_inventory = {}, None
    source = core.read_json(core.SOURCE)
    for locale, entry in state['locales'].items():
        candidate_dir = core.PROJECT / entry['candidate']
        report = core.read_json(candidate_dir / 'candidate.json')
        editorial_path = core.PROJECT / entry['editorial']
        editorial = core.read_json(editorial_path)
        entries = {}
        for name, row in report['files'].items():
            path = core.checked_path(candidate_dir, 'files/' + name)
            core.require(core.sha(path.read_bytes()) == row['sha256'], 'Native payload changed during packaging')
            destination = name if name in source['files'] else DATA + name
            entries['payload/' + destination] = path
        restored_font = 'sharedassets0.assets' not in report['files']
        if restored_font:
            entries['payload/' + DATA + 'sharedassets0.assets'] = original_font
        payload_inventory = {n for n in entries if n.startswith('payload/')}
        core.require(len(payload_inventory) == 79, 'Expected complete 79-file payload')
        if shared_inventory is None:
            shared_inventory = payload_inventory
        core.require(payload_inventory == shared_inventory, 'Locale switch would leave a stale payload file')
        entries.update({'logical/translation.json': core.PROJECT / entry['externalTarget'],
                        'logical/initial-translation.json': core.PROJECT / entry['initialTarget'],
                        'logical/glossary.json': core.PROJECT / entry['glossary'],
                        'metadata/native-candidate.json': candidate_dir / 'candidate.json',
                        'metadata/editorial.json': editorial_path,
                        'metadata/independent-final.json': core.PROJECT / editorial['finalIndependentReport']})
        entries['licenses/CrimsonPro-OFL.txt'] = core.PROJECT / 'resources/fonts/licenses/crimsonpro-OFL.txt'
        entries['licenses/Amiri-OFL.txt'] = core.PROJECT / 'resources/fonts/licenses/amiri-OFL.txt'
        license_dir = candidate_dir / 'licenses'
        if license_dir.exists():
            for path in sorted(license_dir.iterdir()):
                core.require(path.is_file() and path.suffix == '.txt', 'Unexpected license payload')
                name = 'licenses/' + path.name
                core.require(name not in entries or content(entries[name]) == path.read_bytes(), 'Conflicting font license')
                entries[name] = path
        entries['README.txt'] = (
            f'Helltaker + Examtaker, Steam build 6791993, locale {locale}\n'
            'macOS original-file payload — static text draft\n\n'
            'The payload/ directory mirrors paths relative to the game folder. Apply to a closed game after preserving a backup. '
            'Every language carries the same 79 game-relative files, including original-font restoration where appropriate.\n\n'
            'All 969 authored text fields passed structural checks and the independent editorial closure/delta protocol. '
            'Native body carriers, fonts and all 735 initial fields were statically checked. '
            'Final in-game rendering, synthetic bold and effective non-body UI fitting remain deferred. Original textures are unchanged.\n\n'
            'logical/ contains ordinary Unicode translations and the glossary. metadata/ retains validation evidence. '
            'manifest.json pins every archive member and the verified source revision.\n').encode('utf-8')
        manifest = {'format': FORMAT, 'locale': locale, 'kind': 'draft', 'releaseReady': False,
                    'steamBuildId': '6791993', 'sourceFingerprint': state['sourceFingerprint'], 'platform': 'macos',
                    'sourceCodeCommit': revision, 'nativeCandidateSha256': entry['candidateManifestSha256'],
                    'editorialReceiptSha256': entry['editorialSha256'], 'authoredVisibleFields': 969,
                    'completeBodyBlocks': 402, 'initialFieldsReadBack': 735, 'originalFontRestoration': restored_font,
                    'runtimeAcceptance': 'deferred by owner; no game launch for final payloads', 'texturesChanged': False,
                    'validationLimits': state['limits'],
                    'files': {name: {'sha256': core.sha(content(value)), 'bytes': len(content(value))}
                              for name, value in sorted(entries.items())}}
        entries['manifest.json'] = core.json_bytes(manifest)
        archive = output / f'Helltaker-6791993-{locale}-text-draft.zip'
        write_zip(archive, entries)
        verify_locale_archive(archive, entry['candidateManifestSha256'], entry['editorialSha256'])
        results[locale] = {'archive': archive.name, 'sha256': core.sha(archive.read_bytes()), 'bytes': archive.stat().st_size,
                           'payloadFiles': 79, 'authoredVisibleFields': 969, 'candidate': entry['candidate'],
                           'nativeCandidateSha256': entry['candidateManifestSha256'], 'editorialReceiptSha256': entry['editorialSha256']}
        print(locale, 'archive verified', flush=True)
    index = {'format': 'helltaker-all-locales-static-draft-index-v1', 'steamBuildId': '6791993',
             'sourceCodeCommit': revision, 'currentNativeState': str(state_path.relative_to(core.PROJECT)),
             'currentNativeStateSha256': core.sha(state_path.read_bytes()), 'locales': results,
             'counts': {'locales': 30, 'authoredVisibleFields': 29070, 'completeBodyBlocks': 12060},
             'status': 'All 30 static draft archives verified; final in-game acceptance deferred',
             'releaseReady': False, 'texturesChanged': False}
    core.atomic_write(output / 'index.json', core.json_bytes(index))
    readme = b'Helltaker + Examtaker 6791993: all 30 localized static text drafts.\nChoose the ZIP for the desired locale. See its README and manifest before applying the macOS game-relative payload.\nFinal in-game acceptance remains deferred. Original textures unchanged.\n'
    core.atomic_write(output / 'README.txt', readme)
    aggregate_entries = {r['archive']: output / r['archive'] for r in results.values()}
    aggregate_entries.update({'index.json': output / 'index.json', 'README.txt': output / 'README.txt'})
    aggregate = output / 'Helltaker-6791993-all-30-text-drafts.zip'
    write_zip(aggregate, aggregate_entries)
    with zipfile.ZipFile(aggregate) as archive:
        core.require(set(archive.namelist()) == set(aggregate_entries), 'Aggregate archive inventory differs')
        for name, value in aggregate_entries.items():
            core.require(archive.read(name) == content(value), 'Aggregate member differs')
    receipt = {'status': 'All 30 locale archives and aggregate verified against delivered bytes',
               'index': str((output / 'index.json').relative_to(core.PROJECT)), 'indexSha256': core.sha((output / 'index.json').read_bytes()),
               'aggregate': str(aggregate.relative_to(core.PROJECT)), 'aggregateSha256': core.sha(aggregate.read_bytes()),
               'aggregateBytes': aggregate.stat().st_size, 'sourceCodeCommit': revision,
               'sourceStateSha256': core.sha(state_path.read_bytes()), 'localeCount': 30, 'gameWrites': False,
               'gameLaunched': False, 'texturesChanged': False, 'releaseReady': False}
    core.atomic_write(output / 'verified.json', core.json_bytes(receipt))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('state', 'data-root', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(build(args.state, args.data_root, args.output))
