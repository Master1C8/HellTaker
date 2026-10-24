"""Compose verified complex-script display carriers into all native text surfaces."""
import argparse
from collections import defaultdict
from io import BytesIO
from pathlib import Path
import re

import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows
from helltaker_localization.dialogue_scene import patch_speech
from tools.build_initial_text_patch import replace_ui_text
from tools.build_secret_path_patch import patch as secret_patch
from tools.classify_initial_text import validate_preserved
from tools.extract_scene_fields import Decoder
from tools.inventory_unity_assets import ui_text
from tools.verify_unity_roundtrip import metadata


def build(data_root, display_path, pack_path, output):
    data_root, display_path, pack_path, output = map(Path.resolve, (data_root, display_path, pack_path, output))
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents, 'Choose a new project build output')
    display = core.read_json(display_path)
    locale = display['locale']
    core.require(locale in ('ar', 'fa', 'he', 'hi', 'th'), 'Explicit complex-script candidate required')
    for name, digest in display['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Display input changed: ' + name)
    for name, digest in display['files'].items():
        core.require(core.sha((display_path.parent / name).read_bytes()) == digest, 'Display payload changed: ' + name)
    source = core.validate_source(core.read_json(core.SOURCE))
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    initial_path = core.PROJECT / f'translations/{locale}/initial-translation.json'
    target, initial = core.read_json(target_path), core.read_json(initial_path)
    classification_path = core.PROJECT / 'resources/initial-text-classification.json'
    classification = core.read_json(classification_path)
    validate_preserved(classification, initial['values'])
    pack = core.verify_pack(pack_path)
    core.require(pack['locale'] == locale and pack['kind'] == 'draft' and
                 display['sourceFingerprint'] == source['fingerprint'], 'Wrong corpus/pack identity')
    tables = {name: (pack_path / 'files' / name).read_bytes() for name in source['files']}
    for key, record in source['records'].items():
        expected = target['translations'].get(key, {}).get('text', record['text'])
        core.require(core.split_table(tables[record['path']])[record['line'] - 1] == (expected, record['ending']),
                     'Logical table differs from authored target')
    bodies = core.read_json(display_path.parent / 'body-blocks.json')
    body_encoded = core.read_json(display_path.parent / 'body-encoded.json')
    inline = core.read_json(display_path.parent / 'inline-encoded.json')
    initial_encoded = core.read_json(display_path.parent / 'initial-encoded.json')
    inline_bindings = core.read_json(display_path.parent / 'inline-bindings.json')
    initial_bindings = core.read_json(display_path.parent / 'initial-bindings.json')
    unbound = core.read_json(display_path.parent / 'unbound-logical.json')
    core.require(len(bodies) == len(body_encoded) == 402 and len(initial_encoded) == len(initial_bindings) == 404,
                 'Incomplete display compilation')
    fonts = {pid: (display_path.parent / f'font-{pid}.ttf').read_bytes() for pid in (358, 359)}
    faces = {pid: TTFont(BytesIO(data)) for pid, data in fonts.items()}

    def encoded_text(text, pid):
        core.require(all(0xE100 <= ord(c) <= 0xF8FF and ord(c) in faces[pid].getBestCmap() for c in text),
                     'Encoded text escaped its bound PUA font')

    for key, text in inline.items():
        record = source['records'][key]
        core.require(record['role'] == 'visible-text', 'Inline rewrite selected protected text')
        encoded_text(text, inline_bindings[key]['font'])
        rows = core.split_table(tables[record['path']])
        rows[record['line'] - 1] = (text, record['ending'])
        tables[record['path']] = core.join_table(rows)
    objects_path = core.PROJECT / 'evidence/scene-fields-v2/objects.json'
    schema_path = core.PROJECT / 'evidence/unity-discovery-v2/game-fields.json'
    manifest_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    objects = {r['id']: r for r in core.read_json(objects_path)}
    decoder, native = Decoder(core.read_json(schema_path)), core.read_json(manifest_path)
    groups, remaps = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for node, block in bodies.items():
        scene, pid, index = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', node).groups()
        obj = objects[f'{scene}:{pid}']
        table = obj['fields']['txtDir'].replace('\\', '/').lstrip('/')
        original_indices = obj['fields']['dialogueArray'][int(index)]['talkText']
        core.require(block['indices'] == original_indices and
                     [f'{table}:L{i + 1:04d}' for i in original_indices] == [r['id'] for r in block['records']],
                     'Compiled body source mapping differs')
        for record in block['records']:
            key = record['id']
            core.require(record['text'] == target['translations'].get(key, {}).get('text', source['records'][key]['text']),
                         'Compiled body logical wording differs')
        for text in body_encoded[node]:
            encoded_text(text, 358)
        groups[table].append(block)
    plans = {}
    for table, blocks in groups.items():
        tables[table], plans[table] = append_display_rows(
            tables[table], core.sha(tables[table]), blocks,
            encoded_lines={b['nodeId']: body_encoded[b['nodeId']] for b in blocks}, font_sha256=core.sha(fonts[358]))
        for change in plans[table]['remaps']:
            scene, pid, index = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', change['nodeId']).groups()
            remaps[scene][int(pid)].append(dict(change, nodeIndex=int(index), table=table))
    # Logical body rows, three unbound rows and every protected row stay intact.
    for key, record in source['records'].items():
        expected = inline.get(key, target['translations'].get(key, {}).get('text', record['text']))
        ending = record['ending']
        plan = plans.get(record['path'], {})
        if plan.get('finalSourceRowTerminatorAdded') and record['line'] == plan['originalRows']:
            core.require(not ending, 'Unexpected existing final terminator')
            ending = '\r\n'
        core.require(core.split_table(tables[record['path']])[record['line'] - 1] == (expected, ending),
                     'Compiled table rewrite escaped selected display fields')
    for key, entry in unbound.items():
        core.require(target['translations'][key]['text'] == entry['logical'], 'Unbound logical text changed')
    initial_groups = defaultdict(list)
    for row in classification['records']:
        scene, pid, field = row['id'].split(':')
        core.require(field == 'm_Text', 'Unexpected initial field')
        initial_groups[scene].append((int(pid), row))
    payloads, scenes = dict(tables), {}
    for scene in sorted(set(remaps) | set(initial_groups) | {'level21'}):
        original = (data_root / scene).read_bytes()
        core.require(core.sha(original) == native[scene]['sha256'], 'Original native scene changed')
        asset = next(o.assets_file for o in UnityPy.load(original).objects)
        before = {pid: (o.class_id, o.type_id, o.get_raw_data()) for pid, o in asset.objects.items()}
        meta, selected, owners = metadata(asset), {}, {}

        def select(pid, raw, owner):
            core.require(pid not in selected and asset.objects[pid].type.name != 'Texture2D', 'Native layer collision or texture mutation')
            selected[pid], owners[str(pid)] = raw, owner
            asset.objects[pid].set_raw_data(raw)

        for pid, changes in remaps.get(scene, {}).items():
            table = changes[0]['table']
            core.require(all(r['table'] == table for r in changes), 'Mixed component tables')
            plan = plans[table]
            select(pid, patch_speech(before[pid][2], objects[f'{scene}:{pid}']['sha256'], decoder, changes,
                                     plan['originalRows'], plan['originalRows'] + plan['appendedRows']), 'shaped body carrier remap')
        for pid, row in initial_groups.get(scene, []):
            core.require(core.sha(before[pid][2]) == row['rawSha256'], 'Initial object source changed')
            key = row['id']
            value = initial_encoded.get(key, initial['values'][key])
            if key in initial_encoded:
                encoded_text(value, initial_bindings[key]['font'])
                core.require(initial_bindings[key]['logical'] == initial['values'][key], 'Initial logical mapping differs')
            if value != row['source']:
                core.require(asset.objects[pid].type.name == 'MonoBehaviour', 'Unsupported initial renderer change')
                select(pid, replace_ui_text(before[pid][2], row['source'], value), 'font-bound initial shaped text')
        if scene == 'level21':
            core.require(62 not in selected, 'Hint repair conflicts with text mutation')
            hint_tree = asset.objects[62].read_typetree()
            core.require(hint_tree['m_IsActive'] == 1, 'Original hint state changed')
            hint_tree['m_IsActive'] = 0
            selected[62] = asset.objects[62].save_typetree(hint_tree)
            owners['62'] = 'approved original inactive-hint repair'
        payload = asset.save()
        reopened = next(o.assets_file for o in UnityPy.load(payload).objects)
        core.require(metadata(reopened) == meta and set(reopened.objects) == set(before), 'Native metadata or inventory changed')
        for pid, obj in reopened.objects.items():
            core.require((obj.class_id, obj.type_id) == before[pid][:2] and
                         obj.get_raw_data() == selected.get(pid, before[pid][2]), 'Unexpected native object mutation')
        for pid, row in initial_groups.get(scene, []):
            obj = reopened.objects[pid]
            value = ui_text(obj.get_raw_data())['text'] if obj.type.name == 'MonoBehaviour' else obj.read_typetree()['m_Text']
            core.require(value == initial_encoded.get(row['id'], initial['values'][row['id']]), 'Initial shaped readback differs')
        if scene == 'level21':
            core.require(reopened.objects[62].read_typetree() == hint_tree, 'Hint repair readback differs')
        payloads[scene] = payload
        scenes[scene] = {'changedObjects': sorted(selected), 'objectLayers': owners, 'verifiedObjects': len(before),
                         'verifiedInitialFields': len(initial_groups.get(scene, [])), 'allOtherObjectsByteExact': True}
    original_font = (data_root / 'sharedassets0.assets').read_bytes()
    core.require(core.sha(original_font) == native['sharedassets0.assets']['sha256'], 'Original font asset changed')
    asset = next(o.assets_file for o in UnityPy.load(original_font).objects)
    before = {pid: o.get_raw_data() for pid, o in asset.objects.items()}
    meta, font_trees, expected_raw = metadata(asset), {}, {}
    for pid in (358, 359):
        tree = asset.objects[pid].read_typetree()
        face = faces[pid]
        core.require(core.sha(fonts[pid]) == display['fontSha256'][str(pid)] and
                     face['name'].getDebugName(1) == display['fontFamilies'][str(pid)], 'Font face identity differs')
        metrics = display['fontMetrics'][str(pid)]
        scale = tree['m_FontSize'] / face['head'].unitsPerEm
        tree.update(m_FontData=list(fonts[pid]), m_Name=display['fontFamilies'][str(pid)].replace(' ', ''),
                    m_FontNames=[display['fontFamilies'][str(pid)]], m_Ascent=metrics['ascent'] * scale,
                    m_Descent=metrics['descent'] * scale,
                    m_LineSpacing=(metrics['ascent'] - metrics['descent'] + metrics['lineGap']) * scale)
        font_trees[pid] = tree
        expected_raw[pid] = asset.objects[pid].save_typetree(tree)
    payloads['sharedassets0.assets'] = asset.save()
    reopened = next(o.assets_file for o in UnityPy.load(payloads['sharedassets0.assets']).objects)
    core.require(metadata(reopened) == meta and set(reopened.objects) == set(before), 'Font asset inventory changed')
    for pid, obj in reopened.objects.items():
        core.require(obj.get_raw_data() == expected_raw.get(pid, before[pid]), 'Unselected font asset object changed')
    for pid, tree in font_trees.items():
        core.require(reopened.objects[pid].read_typetree() == tree, 'Compiled native font tree readback differs')
    dll = 'Managed/Assembly-CSharp.dll'
    original_dll = (data_root / dll).read_bytes()
    core.require(core.sha(original_dll) == native[dll]['sha256'], 'Original managed source changed')
    payloads[dll] = secret_patch(original_dll)[0]
    ledger_path = core.PROJECT / 'resources/original-findings-review.json'
    repairs = {r['asset']: r for r in core.read_json(ledger_path)['nativeRepairExceptions']}
    core.require(core.sha(payloads[dll]) == repairs[dll]['candidateSha256'], 'Approved managed repair differs')
    dependencies = [display_path, pack_path / 'pack.json', target_path, initial_path, classification_path,
                    manifest_path, objects_path, schema_path, ledger_path, Path(__file__).resolve()]
    dependencies += [core.PROJECT / 'helltaker_localization' / name for name in ('dialogue_rows.py', 'dialogue_scene.py', 'core.py')]
    dependencies += [core.PROJECT / 'tools' / name for name in ('build_initial_text_patch.py', 'build_secret_path_patch.py',
                     'classify_initial_text.py', 'extract_scene_fields.py', 'inventory_unity_assets.py', 'verify_unity_roundtrip.py')]
    inputs = {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in dependencies}
    licenses = {name: core.PROJECT / 'resources/fonts/licenses' / file for name, file in
                [('licenses/CrimsonPro-OFL.txt', 'crimsonpro-OFL.txt'), ('licenses/Amiri-OFL.txt', 'amiri-OFL.txt')]}
    if locale in ('he', 'hi', 'th'):
        licenses['licenses/Noto-OFL.txt'] = core.PROJECT / 'resources/fonts/vendor/noto-complex/OFL-1.1.txt'
    for path in licenses.values():
        inputs[str(path.relative_to(core.PROJECT))] = core.sha(path.read_bytes())
    report = {'schemaVersion': 1, 'format': 'helltaker-full-text-complex-static-candidate', 'locale': locale,
              'kind': 'draft', 'releaseReady': False,
              'status': 'All bound complex-script text composed and native fields reread; no runtime/UI screen-fit/release acceptance',
              'sourceFingerprint': source['fingerprint'], 'inputs': inputs, 'display': str(display_path.relative_to(core.PROJECT)),
              'counts': {**display['counts'], 'externalProtected': 21, 'tables': 47, 'nativeScenes': len(scenes),
                         'verifiedInitialFields': sum(s['verifiedInitialFields'] for s in scenes.values()), 'fontObjectsChanged': 2},
              'tables': plans, 'scenes': scenes, 'fontSha256': display['fontSha256'], 'unboundLogicalIds': list(unbound),
              'files': {name: {'sha256': core.sha(data), 'sourceSha256': source['files'][name]['sha256']
                        if name in source['files'] else native[name]['sha256']} for name, data in payloads.items()},
              'licenseFiles': {name: core.sha(path.read_bytes()) for name, path in licenses.items()},
              'limits': display['limits'] + ['Inline and initial strings are font-bound PUA display representations; logical authored inputs retained.',
                                            'All original textures unchanged. No launch, installation or source-game writes.'],
              'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False}
    for name, digest in inputs.items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during native composition')
    output.mkdir(parents=True)
    for name, data in payloads.items():
        core.atomic_write(output / 'files' / name, data)
        core.require((output / 'files' / name).read_bytes() == data, 'Written native payload differs')
    for name, path in licenses.items():
        core.atomic_write(output / name, path.read_bytes())
        core.require(core.sha((output / name).read_bytes()) == report['licenseFiles'][name], 'Written license differs')
    core.atomic_write(output / 'candidate.json', core.json_bytes(report))
    return report['counts']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('data-root', 'display', 'pack', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(build(args.data_root, args.display, args.pack, args.output))
