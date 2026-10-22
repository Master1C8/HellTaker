#!/usr/bin/env python3
"""Build a verified initial-UI-text payload outside game data; never install it.

Draft/probe only. Source inventory and editorial acceptance remain separate gates.
Every non-text object and every UI prefix must survive byte-for-byte.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import UnityPy
from helltaker_localization import core
from tools.classify_initial_text import validate_preserved
from tools.inventory_unity_assets import ui_text
from tools.verify_unity_roundtrip import metadata


def replace_ui_text(raw, expected, target):
    parsed = ui_text(raw)
    core.require(parsed['text'] == expected, 'Initial UI text source mismatch')
    encoded = target.encode('utf-8')
    result = raw[:parsed['offset']] + struct.pack('<i', len(encoded)) + encoded
    result += b'\0' * (-len(result) % 4)
    checked = ui_text(result)
    core.require(checked['text'] == target, 'Initial UI target mismatch')
    core.require(checked['protectedPrefixSha256'] == parsed['protectedPrefixSha256'],
                 'Protected UI prefix changed')
    return result


def build(data_root, target_path, output):
    root, output = data_root.resolve(), output.resolve()
    core.require(not output.exists() and root != output and root not in output.parents,
                 'Choose a new output outside game data')
    core.require(core.PROJECT / 'build' in output.parents, 'Output must be under project build/')
    manifest_path = core.PROJECT / 'resources/initial-text-classification.json'
    manifest = core.read_json(manifest_path)
    target = core.read_json(target_path)
    core.require(target['kind'] in ('probe', 'draft'), 'Release acceptance is not implemented')
    core.require(target['locale'] in core.LOCALES and target['locale'] != 'en', 'Unknown target locale')
    core.require(target['sourceManifestSha256'] == core.sha(manifest_path.read_bytes()),
                 'Source manifest fingerprint mismatch')
    validate_preserved(manifest, target['values'])
    sources = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    groups = {}
    for row in manifest['records']:
        asset, pid, field = row['id'].split(':')
        core.require(re.fullmatch(r'level[0-9]+', asset) and field == 'm_Text', 'Unexpected native binding')
        groups.setdefault(asset, []).append((int(pid), row))
    prepared, reports = {}, []
    for name, rows in sorted(groups.items()):
        original = (root / name).read_bytes()
        core.require(core.sha(original) == sources[name]['sha256'], 'Native source mismatch: ' + name)
        env = UnityPy.load(original)
        asset = next(o.assets_file for o in env.objects)
        before = {k: (o.class_id, o.type_id, o.get_raw_data()) for k, o in asset.objects.items()}
        before_metadata = metadata(asset)
        changed = []
        for pid, row in rows:
            obj = asset.objects[pid]
            core.require(core.sha(obj.get_raw_data()) == row['rawSha256'], 'Object source mismatch: ' + row['id'])
            value = target['values'][row['id']]
            if value == row['source']:
                continue
            core.require(obj.type.name == 'MonoBehaviour', 'Only UI.Text changes are supported')
            obj.set_raw_data(replace_ui_text(obj.get_raw_data(), row['source'], value))
            changed.append(pid)
        payload = asset.save()
        after_env = UnityPy.load(payload)
        after = next(o.assets_file for o in after_env.objects)
        core.require(metadata(after) == before_metadata, 'Native metadata changed')
        core.require(set(after.objects) == set(before), 'Native object set changed')
        for pid, obj in after.objects.items():
            old_class, old_type, raw = before[pid]
            core.require((obj.class_id, obj.type_id) == (old_class, old_type), 'Object identity changed')
            if pid not in changed:
                core.require(obj.get_raw_data() == raw, 'Unselected object changed')
        for pid, row in rows:
            obj = after.objects[pid]
            actual = (ui_text(obj.get_raw_data())['text'] if obj.type.name == 'MonoBehaviour'
                      else obj.read_typetree()['m_Text'])
            core.require(actual == target['values'][row['id']], 'Reopened field mismatch')
            if pid in changed:
                core.require(ui_text(obj.get_raw_data())['protectedPrefixSha256'] ==
                             ui_text(before[pid][2])['protectedPrefixSha256'], 'Reopened UI prefix changed')
        prepared[name] = payload
        reports.append({'asset': name, 'sourceSha256': core.sha(original), 'outputSha256': core.sha(payload),
                        'changedObjectIds': changed, 'verifiedFields': len(rows), 'verifiedObjects': len(before)})
    # Validate everything before creating output. Incomplete output never gets a success receipt.
    output.mkdir(parents=True)
    for name, payload in prepared.items():
        (output / name).write_bytes(payload)
        core.require((output / name).read_bytes() == payload, 'Written payload mismatch')
    for row in reports:
        core.require(core.sha((root / row['asset']).read_bytes()) == row['sourceSha256'], 'Input changed during build')
    report = {'schemaVersion': 1, 'kind': target['kind'], 'locale': target['locale'],
              'status': 'static serialization passed; not runtime or editorial acceptance',
              'sourceManifestSha256': target['sourceManifestSha256'],
              'targetSha256': core.sha(target_path.read_bytes()), 'builderSha256': core.sha(Path(__file__).read_bytes()),
              'files': reports, 'changedFields': sum(len(r['changedObjectIds']) for r in reports),
              'verifiedFields': sum(r['verifiedFields'] for r in reports),
              'allUnselectedObjectsByteExact': True, 'sourceWrites': False,
              'texturePolicy': 'No texture objects or external resources are modified.'}
    (output / 'report.json').write_bytes(core.json_bytes(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = build(args.data_root, args.target, args.output)
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}))


if __name__ == '__main__':
    main()
