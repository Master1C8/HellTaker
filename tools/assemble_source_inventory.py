#!/usr/bin/env python3
"""Bind discovered source surfaces into one locale-independent inventory.

This consolidates coverage and retains original findings with bounded dispositions.
It neither translates content nor certifies uninspected source or runtime behavior.
"""
import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core


def validate_findings_review(scene, review, files):
    core.require(review['status'] == 'technical-dispositions-reviewed; full source handoff pending',
                 'Unexpected source-review status')
    expected = {(r['id'], r['kind']) for r in scene['findings']}
    rows = review['findings']
    core.require(len(rows) == len(expected) and {(r['id'], r['kind']) for r in rows} == expected,
                 'Source-review finding coverage mismatch')
    allowed = {'retained-inactive', 'retained-outside-reviewed-routes', 'disabled-invalid-offboard-hint'}
    core.require(all(r['disposition'] in allowed and r['evidence'] in review['inputSha256'] for r in rows),
                 'Unknown or unbound finding disposition')
    repairs = review['nativeRepairExceptions']
    core.require(len(repairs) == 2 and {r['asset'] for r in repairs} == {'level21','Managed/Assembly-CSharp.dll'},
                 'Unexpected native repair scope')
    for repair in repairs:
        core.require(repair['sourceSha256'] == files[repair['asset']]['sha256'], 'Repair/source mismatch')
        core.require(repair['runtimeEvidence'] in review['inputSha256'], 'Unbound runtime evidence')
        if repair['asset'] == 'level21':
            core.require((repair.get('object'),repair['field'],repair['before'],repair['after']) ==
                         ('level21:62','m_IsActive',1,0), 'Unexpected scene repair fields')
        else:
            core.require((repair['before'],repair['after']) == ('\\local\\9.json','/local/9.json'),
                         'Unexpected managed path repair')
    core.require(review['texturesChanged'] is False and review['translationAuthored'] is False,
                 'Review exceeded authorized scope')
    core.require(review['missingRequiredLinesForReviewedRoutes'] is False, 'Required source gaps remain')
    return dict(collections.Counter(r['disposition'] for r in rows))


def validate_review_evidence(review, evidence):
    for row in review['findings']:
        bound = evidence[row['evidence']]
        if row['disposition'] in ('retained-inactive','retained-outside-reviewed-routes'):
            core.require(row['id'] in bound.get('findingIds',[]), 'Finding missing from bound review')
        else:
            core.require(row['id'].startswith('level21:909:') and bound['candidate']['asset']=='level21',
                         'Disabled hint does not match runtime review')
    for repair in review['nativeRepairExceptions']:
        bound = evidence[repair['runtimeEvidence']]
        candidate = bound['candidate'] if repair['asset']=='level21' else bound['controlledInputs']['assemblyRepair']
        core.require(candidate['asset']==repair['asset'] and candidate['beforeSha256']==repair['sourceSha256']
                     and candidate['candidateSha256']==repair['candidateSha256'], 'Runtime repair fingerprint mismatch')
        core.require(candidate['restoration']=='passed', 'Runtime repair restoration not verified')


def assemble(game_root):
    inputs = {}

    def read(relative):
        path = core.PROJECT / relative
        inputs[relative] = core.sha(path.read_bytes())
        return core.read_json(path)

    source = read('resources/source.json')
    core.validate_source(source)
    initial = read('resources/initial-text-classification.json')
    managed = read('resources/managed-literals.json')
    scene = read('evidence/scene-fields-v2/scene-contract-v4.json')
    native = read('evidence/unity-discovery-v2/objects.json')
    files = read('evidence/unity-discovery-v2/source-files.json')
    textures = read('evidence/unity-discovery-v2/textures.json')
    policy = read('resources/embedded-text-policy.json')
    finding_review = read('resources/original-findings-review.json')
    dispositions = validate_findings_review(scene, finding_review, files)
    evidence = {}
    for path, expected_hash in finding_review['inputSha256'].items():
        evidence[path] = read(path)
        core.require(inputs[path] == expected_hash, 'Source-review evidence changed: ' + path)
    validate_review_evidence(finding_review, evidence)
    core.require(scene['sourceFingerprint'] == source['fingerprint'], 'Scene/table version mismatch')
    core.require(policy['counts']['localizeVisibleWording'] == 0, 'Owner texture preservation policy changed')
    for path, row in source['files'].items():
        core.require(core.sha((game_root / path).read_bytes()) == row['sha256'], 'Installed table mismatch: ' + path)
    data_root = game_root / 'helltaker_osx.app/Contents/Resources/Data'
    for path, row in files.items():
        core.require(core.sha((data_root / path).read_bytes()) == row['sha256'], 'Installed native mismatch: ' + path)
    core.require(core.sha((data_root / 'Managed/Assembly-CSharp.dll').read_bytes()) == managed['assemblySha256'],
                 'Managed literal assembly binding mismatch')
    core.require(core.sha((core.PROJECT / 'evidence/scene-fields-v2/all-game-qualified-v2.il.txt').read_bytes()) == managed['ilSha256'],
                 'Managed literal IL binding mismatch')
    native_by_id = {r['id']: r for r in native}
    core.require(len(native_by_id) == len(native), 'Duplicate native ID')
    for row in initial['records']:
        native_id = row['id'].removesuffix(':m_Text')
        core.require(native_by_id[native_id]['sha256'] == row['rawSha256'], 'Initial/native source mismatch')
    for row in scene['protectedObjects']:
        core.require(native_by_id[row['id']]['sha256'] == row['sha256'], 'Protected native source mismatch')
    texture_ids = {r['id'] for r in textures}
    core.require(len(texture_ids) == len(textures), 'Duplicate texture ID')
    core.require(texture_ids == {r['id'] for r in native if r['type'] == 'Texture2D'}, 'Texture inventory mismatch')
    core.require({r['id'] for r in policy['assets']} <= texture_ids, 'Unknown texture policy ID')
    surfaces = {
        'external-visible': [key for key, row in source['records'].items() if row['role'] == 'visible-text'],
        'external-preserve': [key for key, row in source['records'].items() if row['role'] != 'visible-text'],
        'initial-visible': [r['id'] for r in initial['records'] if r['role'] == 'localize-display'],
        'initial-preserve': [r['id'] for r in initial['records'] if r['role'] == 'preserve-exactly'],
        'managed-preserve': [r['id'] for r in managed['records']],
        'custom-string-preserve': [r['id'] for r in scene['protectedStrings']],
    }
    flattened = [key for rows in surfaces.values() for key in rows]
    core.require(len(flattened) == len(set(flattened)), 'Duplicate cross-surface field ID')
    core.require(all(r['classification'] == 'preserve-exactly' for r in scene['protectedStrings']), 'Unclassified custom string')
    core.require(all(r['treatment'] == 'preserve-exactly' for r in managed['records']), 'Unclassified managed literal')
    missing = [r['path'].lstrip('/') for r in scene['findings'] if r['kind'] == 'unresolved-table']
    for path in missing:
        core.require(not (game_root / path).exists(), 'Previously missing source now exists; re-extract before handoff')
    streaming = {name: row['sha256'] for name, row in files.items() if name.endswith(('.resS', '.resource'))}
    result = {
        'schemaVersion': 1, 'game': 'helltaker', 'steamBuildId': source['steamBuildId'],
        'sourceLocale': source['sourceLocale'], 'localeScope': 'Every canonical non-English target uses this same inventory.',
        'inputSha256': inputs, 'surfaces': surfaces,
        'counts': {key: len(value) for key, value in surfaces.items()},
        'translationUnits': len(surfaces['external-visible']) + len(surfaces['initial-visible']),
        'texturePreservation': {'ownerInstruction': 'не трогай текстуры',
                                'objects': {key: native_by_id[key]['sha256'] for key in sorted(texture_ids)},
                                'externalResources': streaming,
                                'meaning': 'Original Texture2D payloads and streamed resources stay exact; includes artwork with English wording.'},
        'protectedObjectManifest': 'evidence/scene-fields-v2/scene-contract-v4.json',
        'sourceExceptions': scene['findings'], 'missingOriginalTables': missing,
        'sourceExceptionReview': finding_review,
        'sourceDispositionCounts': dispositions,
        'sourceExceptionCounts': dict(collections.Counter(r['kind'] for r in scene['findings'])),
        'status': 'Discovered surfaces and enumerated original findings reviewed; full source handoff remains needs-review.',
        'acceptance': {'inventoryBindings': 'passed', 'installedSourceHashes': 'passed',
                       'allSourceAvailable': 'Reviewed routes need no missing lines; dormant original gaps retained. Full source handoff pending.',
                       'nativeRepairs': 'Runtime bounds recorded; composition into locale packages remains pending',
                       'specialScenes': 'separate acceptance required', 'runtime': 'not established by this tool'},
        'limits': ['No missing English text is reconstructed or counted as translated.',
                   'Source exceptions retain their bounded classifications; no global unreachability claim.',
                   '969 discovered visible occurrences are not 969 unique phrases or accepted translations.',
                   'Coverage of any undiscovered surface is not asserted by consolidation.'],
        'recipeSha256': core.sha(Path(__file__).read_bytes()), 'gameWrites': False,
    }
    result['fingerprint'] = core.fingerprint(result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Choose a new inventory path; retain prior versions')
    result = assemble(args.game_root.resolve())
    args.output.write_bytes(core.json_bytes(result))
    print(json.dumps({'counts': result['counts'], 'translationUnits': result['translationUnits'],
                      'sourceExceptions': result['sourceExceptionCounts'], 'status': result['status']}))
