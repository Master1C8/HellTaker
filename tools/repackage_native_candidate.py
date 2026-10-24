"""Replace compiled layout bytes in one existing reviewed logical locale ZIP."""
import argparse
import json
from pathlib import Path
import zipfile

from helltaker_localization import core
from tools.package_full_text_drafts import (
    DATA, committed_revision, verify_locale_archive, write_zip,
)


def build(candidate_dir, output):
    candidate_dir, output = candidate_dir.resolve(), output.resolve()
    report_path = candidate_dir/'candidate.json'
    report = core.read_json(report_path)
    locale = report['locale']
    index = core.read_json(core.PROJECT/'evidence/full-text-draft-delivery-index-2026-10-24-001.json')['locales'][locale]
    old_path = core.PROJECT/'dist/helltaker-6791993-text-drafts-001'/index['archive']
    core.require(core.sha(old_path.read_bytes()) == index['sha256'], 'Trusted original archive changed')
    old_manifest = verify_locale_archive(old_path, index['nativeCandidateSha256'], index['editorialReceiptSha256'])
    code = [Path(__file__).resolve()]
    for name, digest in report['inputs'].items():
        path = core.PROJECT/name
        core.require(core.sha(path.read_bytes()) == digest, 'Candidate input changed: '+name)
        if path.suffix == '.py':
            code.append(path)
    for name in ('translation.json','initial-translation.json'):
        code.append(core.PROJECT/f'translations/{locale}'/name)
    code.append(core.PROJECT/f'data/games/helltaker/locales/{locale}.json')
    revision = committed_revision(code)
    with zipfile.ZipFile(old_path) as archive:
        entries = {n: archive.read(n) for n in old_manifest['files']}
    old_candidate = json.loads(entries['metadata/native-candidate.json'])
    for path, member in [(core.PROJECT/f'translations/{locale}/translation.json','logical/translation.json'),
                         (core.PROJECT/f'translations/{locale}/initial-translation.json','logical/initial-translation.json'),
                         (core.PROJECT/f'data/games/helltaker/locales/{locale}.json','logical/glossary.json')]:
        core.require(path.read_bytes() == entries[member], 'Reviewed logical wording changed')
    source = core.read_json(core.SOURCE)
    replaced = []
    for name, descriptor in report['files'].items():
        payload = (candidate_dir/'files'/name).read_bytes()
        core.require(core.sha(payload) == descriptor['sha256'], 'Candidate payload changed: '+name)
        relative = name if name in source['files'] else DATA+name
        key = 'payload/'+relative
        core.require(key in entries, 'New candidate changes payload inventory')
        if name in source['files']:
            if name in old_candidate['tables']:
                count = old_candidate['tables'][name]['originalRows']
                core.require(core.split_table(payload)[:count] == core.split_table(entries[key])[:count],
                             'Authored table prefix changed')
            else:
                core.require(payload == entries[key], 'Non-carrier table changed')
        if entries[key] != payload:
            replaced.append(relative)
        entries[key] = payload
    font_key = 'payload/'+DATA+'sharedassets0.assets'
    with zipfile.ZipFile(old_path) as archive:
        core.require(entries[font_key] == archive.read(font_key), 'Layout correction must retain exact font asset bytes')
    entries['metadata/native-candidate.json'] = report_path.read_bytes()
    manifest = dict(old_manifest)
    manifest.update(sourceCodeCommit=revision, nativeCandidate=str(candidate_dir.relative_to(core.PROJECT)),
                    layoutCorrection={'supersedesArchiveSha256':index['sha256'],
                                      'changedPayloadFiles':replaced, 'authoredWordingChanged':False,
                                      'fontAssetBytesChanged':False, 'texturesChanged':False,
                                      'nativeAcceptance':'pending'})
    manifest['files'] = {n:{'sha256':core.sha(data),'bytes':len(data)} for n,data in entries.items()}
    entries['manifest.json'] = core.json_bytes(manifest)
    core.require(core.PROJECT/'dist' in output.parents and not output.exists(), 'New project dist ZIP required')
    output.parent.mkdir(parents=True, exist_ok=True)
    write_zip(output, entries)
    verified = verify_locale_archive(output, core.sha(report_path.read_bytes()), index['editorialReceiptSha256'])
    receipt = {'locale':locale, 'archivePath':str(output.relative_to(core.PROJECT)),
               'sha256':core.sha(output.read_bytes()), 'bytes':output.stat().st_size,
               'nativeCandidateSha256':core.sha(report_path.read_bytes()),
               'editorialReceiptSha256':index['editorialReceiptSha256'],
               'sourceCodeCommit':revision, 'changedPayloadFiles':replaced,
               'authoredWordingChanged':False, 'fontAssetBytesChanged':False,
               'texturesChanged':False, 'nativeAcceptance':'pending',
               'logicalEditorial':'Exact previously reviewed logical texts and editorial receipt retained'}
    core.atomic_write(output.with_suffix('.zip.json'), core.json_bytes(receipt))
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--candidate', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    print(build(args.candidate,args.output))
