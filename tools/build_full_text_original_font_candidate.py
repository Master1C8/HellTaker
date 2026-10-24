"""Compose all visible text and complete dialogue carriers outside the game.

Original-font locales only. Static candidate, never installation or release.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import re

import UnityPy
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows
from helltaker_localization.dialogue_scene import patch_speech
from tools.build_initial_text_patch import replace_ui_text
from tools.build_secret_path_patch import patch as secret_patch
from tools.classify_initial_text import validate_preserved
from tools.extract_scene_fields import Decoder
from tools.inventory_unity_assets import ui_text
from tools.verify_unity_roundtrip import metadata


def build(data_root, layout_path, pack_path, output):
    data_root, layout_path, pack_path, output = map(Path.resolve, (data_root, layout_path, pack_path, output))
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents,
                 'Choose a new build output outside game data')
    layout = core.read_json(layout_path)
    locale = layout['locale']
    core.require(not layout['overflow'] and len(layout['layouts']) == 402, 'Incomplete body layout')
    for name, digest in layout['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Layout dependency changed: ' + name)
    source = core.validate_source(core.read_json(core.SOURCE))
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    initial_path = core.PROJECT / f'translations/{locale}/initial-translation.json'
    target, initial = core.read_json(target_path), core.read_json(initial_path)
    classification_path = core.PROJECT / 'resources/initial-text-classification.json'
    classification = core.read_json(classification_path)
    core.require(target['locale'] == initial['locale'] == locale and initial['kind'] == 'draft', 'Wrong authored inputs')
    core.require(initial['sourceManifestSha256'] == core.sha(classification_path.read_bytes()), 'Initial source changed')
    validate_preserved(classification, initial['values'])
    core.require(len(target['translations']) == 565, 'Incomplete external target')
    pack = core.verify_pack(pack_path)
    core.require(pack['locale'] == locale and pack['kind'] == 'draft', 'Wrong draft pack')
    for key, record in source['records'].items():
        expected = target['translations'].get(key, {}).get('text', record['text'])
        core.require(core.split_table((pack_path / 'files' / record['path']).read_bytes())[record['line'] - 1]
                     == (expected, record['ending']), 'Authored pack mismatch: ' + key)
    manifest_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    native = core.read_json(manifest_path)
    for name in ('sharedassets0.assets', 'sharedassets21.assets'):
        core.require(core.sha((data_root / name).read_bytes()) == native[name]['sha256'],
                     'Original font asset changed: ' + name)
    objects_path = core.PROJECT / 'evidence/scene-fields-v2/objects.json'
    objects = {r['id']: r for r in core.read_json(objects_path)}
    schema_path = core.PROJECT / 'evidence/unity-discovery-v2/game-fields.json'
    decoder = Decoder(core.read_json(schema_path))
    groups, remaps = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for node, row in layout['layouts'].items():
        scene, pid, index = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', node).groups()
        obj = objects[f'{scene}:{pid}']
        table = obj['fields']['txtDir'].replace('\\', '/').lstrip('/')
        indices = obj['fields']['dialogueArray'][int(index)]['talkText']
        core.require([f'{table}:L{i + 1:04d}' for i in indices] == [r['id'] for r in row['records']],
                     'Body identity differs')
        for record in row['records']:
            key = record['id']
            core.require(record['text'] == target['translations'].get(key, {}).get('text', source['records'][key]['text']),
                         'Layout wording differs')
        size = row['budget']['font_size_px']
        core.require(size in (36, 34, 32, 30, 28), 'Unexpected body size')
        groups[table].append({'nodeId': node, 'indices': indices, 'records': row['records'],
                              'expectedSourceRows': [r['text'] for r in row['records']],
                              'lines': row['lines'], 'displayFontSize': size if size != 36 else None})
    payloads, plans = {}, {}
    for name in source['files']:
        raw = (pack_path / 'files' / name).read_bytes()
        if name not in groups:
            payloads[name] = raw
            continue
        payloads[name], plans[name] = append_display_rows(raw, core.sha(raw), groups[name])
        for change in plans[name]['remaps']:
            scene, pid, index = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', change['nodeId']).groups()
            remaps[scene][int(pid)].append(dict(change, nodeIndex=int(index), table=name))
    initial_groups = defaultdict(list)
    for row in classification['records']:
        scene, pid, field = row['id'].split(':')
        core.require(field == 'm_Text', 'Unknown initial field')
        initial_groups[scene].append((int(pid), row))
    scenes = {}
    for scene in sorted(set(remaps) | set(initial_groups) | {'level21'}):
        original = (data_root / scene).read_bytes()
        core.require(core.sha(original) == native[scene]['sha256'], 'Original scene changed')
        asset = next(o.assets_file for o in UnityPy.load(original).objects)
        before = {pid: (o.class_id, o.type_id, o.get_raw_data()) for pid, o in asset.objects.items()}
        meta, selected, owners = metadata(asset), {}, {}

        def select(pid, raw, owner):
            core.require(pid not in selected and asset.objects[pid].type.name != 'Texture2D',
                         'Conflicting object layers or texture mutation')
            selected[pid], owners[str(pid)] = raw, owner
            asset.objects[pid].set_raw_data(raw)

        for pid, changes in remaps.get(scene, {}).items():
            table = changes[0]['table']
            core.require(all(c['table'] == table for c in changes), 'Mixed component tables')
            plan = plans[table]
            raw = patch_speech(before[pid][2], objects[f'{scene}:{pid}']['sha256'], decoder, changes,
                               plan['originalRows'], plan['originalRows'] + plan['appendedRows'])
            select(pid, raw, 'complete dialogue carrier remap')
        for pid, row in initial_groups.get(scene, []):
            core.require(core.sha(before[pid][2]) == row['rawSha256'], 'Initial object source changed')
            value = initial['values'][row['id']]
            if value != row['source']:
                core.require(asset.objects[pid].type.name == 'MonoBehaviour', 'Unsupported changed initial renderer')
                select(pid, replace_ui_text(before[pid][2], row['source'], value), 'initial visible text')
        if scene == 'level21':
            core.require(62 not in selected, 'Hint repair conflicts with a text layer')
            tree = asset.objects[62].read_typetree()
            core.require(tree['m_IsActive'] == 1, 'Original hint state changed')
            tree['m_IsActive'] = 0
            # ObjectReader.get_raw_data() reads its original stream even after
            # set_raw_data. Bind the bytes returned by serialization, then
            # verify them through a freshly reopened asset below.
            selected[62] = asset.objects[62].save_typetree(tree)
            owners['62'] = 'approved original inactive-hint repair'
        raw = asset.save()
        reopened = next(o.assets_file for o in UnityPy.load(raw).objects)
        core.require(metadata(reopened) == meta and set(reopened.objects) == set(before), 'Native metadata/inventory differs')
        if scene == 'level21':
            core.require(reopened.objects[62].read_typetree() == tree, 'Reopened hint repair differs')
        for pid, obj in reopened.objects.items():
            core.require((obj.class_id, obj.type_id) == before[pid][:2] and
                         obj.get_raw_data() == selected.get(pid, before[pid][2]),
                         f'Unexpected native object mutation: {scene}:{pid} '
                         f'identity={before[pid][:2]}->{(obj.class_id, obj.type_id)} '
                         f'expected={core.sha(selected.get(pid, before[pid][2]))} '
                         f'actual={core.sha(obj.get_raw_data())} layer={owners.get(str(pid))}')
        for pid, row in initial_groups.get(scene, []):
            obj = reopened.objects[pid]
            value = ui_text(obj.get_raw_data())['text'] if obj.type.name == 'MonoBehaviour' else obj.read_typetree()['m_Text']
            core.require(value == initial['values'][row['id']], 'Composed initial readback differs')
        payloads[scene] = raw
        scenes[scene] = {'changedObjects': sorted(selected), 'objectLayers': owners,
                         'verifiedObjects': len(before), 'verifiedInitialFields': len(initial_groups.get(scene, [])),
                         'allOtherObjectsByteExact': True}
    dll = 'Managed/Assembly-CSharp.dll'
    original_dll = (data_root / dll).read_bytes()
    core.require(core.sha(original_dll) == native[dll]['sha256'], 'Original managed source changed')
    payloads[dll] = secret_patch(original_dll)[0]
    ledger_path = core.PROJECT / 'resources/original-findings-review.json'
    repairs = {r['asset']: r for r in core.read_json(ledger_path)['nativeRepairExceptions']}
    core.require(core.sha(payloads[dll]) == repairs[dll]['candidateSha256'], 'Managed repair differs from approved ledger')
    for name, plan in plans.items():
        compiled = core.split_table(payloads[name])
        core.require(len(compiled) == plan['originalRows'] + plan['appendedRows'], 'Compiled row count differs')
        for remap in plan['remaps']:
            for index, line in zip(remap['compiledIndices'], remap['lines']):
                size = remap['displayFontSize']
                expected = f"<size={size}>" + line['logical'] + '</size>' if size else line['logical']
                core.require(compiled[index] == (expected, '\r\n'), 'Reopened complete carrier differs')
    paths = [layout_path, pack_path / 'pack.json', target_path, initial_path, classification_path,
             manifest_path, objects_path, schema_path, ledger_path, Path(__file__).resolve()]
    paths += [core.PROJECT / p for p in ['helltaker_localization/dialogue_rows.py',
              'helltaker_localization/dialogue_scene.py', 'tools/build_initial_text_patch.py',
              'tools/build_secret_path_patch.py', 'tools/verify_unity_roundtrip.py']]
    report = {'schemaVersion': 1, 'format': 'helltaker-full-text-original-font-static-candidate',
              'locale': locale, 'kind': 'draft', 'releaseReady': False,
              'status': 'all text composed and native bytes reread; not runtime, visual or release acceptance',
              'sourceFingerprint': source['fingerprint'],
              'inputs': {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in paths},
              'counts': {'externalVisible': 565, 'externalProtected': 21, 'initialDisplay': 404,
                         'initialPreserved': 331, 'remappedBodies': 402, 'tables': 47,
                         'nativeScenes': len(scenes), 'verifiedInitialFields': sum(x['verifiedInitialFields'] for x in scenes.values())},
              'tables': plans, 'scenes': scenes,
              'files': {name: {'sha256': core.sha(raw), 'sourceSha256': source['files'][name]['sha256']
                        if name in source['files'] else native[name]['sha256']} for name, raw in payloads.items()},
              'limits': ['Body model excludes synthetic bold; other UI/3D consumers measured only.',
                         'Original fonts and all textures retained. No game launch or installed-file write.',
                         'Appended carrier rows preserve original table byte prefixes; not an ordinary source-row-count pack.',
                         'Independent editorial status is separate; no acceptance inherited from this build.'],
              'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False}
    output.mkdir(parents=True)
    for name, raw in payloads.items():
        core.atomic_write(output / 'files' / name, raw)
        core.require((output / 'files' / name).read_bytes() == raw, 'Written candidate payload differs')
    for name, digest in report['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during composition')
    core.atomic_write(output / 'candidate.json', core.json_bytes(report))
    return report['counts']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('data-root', 'layout', 'pack', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(build(args.data_root, args.layout, args.pack, args.output))
