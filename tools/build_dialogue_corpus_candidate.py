"""Compose a complete Russian dialogue candidate without installing or launching."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import UnityPy
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows
from helltaker_localization.dialogue_scene import patch_speech
from tools.extract_scene_fields import Decoder


def build(candidate, output):
    candidate, output = candidate.resolve(), output.resolve()
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents, 'Choose a new build output')
    layout_path = candidate / 'layout.json'
    layout = core.read_json(layout_path)
    for path, expected in layout['inputs'].items():
        core.require(core.sha((core.PROJECT / path).read_bytes()) == expected, 'Stale layout input: ' + path)
    core.require(not layout['overflow'], 'Unresolved dialogue overflow')
    core.require(layout['locale'] == 'ru', 'Native logical-text candidate currently supports Russian only')
    source = core.validate_source(core.read_json(core.SOURCE))
    pack_path = candidate / 'pack'
    pack = core.verify_pack(pack_path)
    patch = core.read_json(candidate / 'patch.json')
    core.require(pack['fingerprint'] == patch['packFingerprint'], 'Candidate table pack changed')
    font_bytes = (candidate / 'sharedassets0.assets').read_bytes()
    core.require(core.sha(font_bytes) == patch['patchSha256'], 'Candidate font changed')
    objects_path = core.PROJECT / 'evidence/scene-fields-v2/objects.json'
    objects = {r['id']: r for r in core.read_json(objects_path)}
    schema_path = core.PROJECT / 'evidence/unity-discovery-v2/game-fields.json'
    decoder = Decoder(core.read_json(schema_path))
    groups = defaultdict(list)
    for node, row in layout['layouts'].items():
        match = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', node)
        core.require(match is not None, 'Unknown node identity')
        scene, object_id, index = match.groups()
        obj = objects[f'{scene}:{object_id}']
        table = obj['fields']['txtDir'].replace('\\', '/').lstrip('/')
        indices = obj['fields']['dialogueArray'][int(index)]['talkText']
        expected_ids = [f'{table}:L{i+1:04d}' for i in indices]
        core.require(expected_ids == [r['id'] for r in row['records']], 'Scene/source row mismatch: ' + node)
        size = row['budget']['font_size_px']
        core.require(size in (36,34,32,30,28), 'Unsupported native size markup')
        groups[table].append({'nodeId': node, 'indices': indices,
                              'expectedSourceRows': [r['text'] for r in row['records']],
                              'records': row['records'], 'lines': row['lines'],
                              'displayFontSize': size if size != 36 else None})
    payloads, table_plans, scene_remaps = {}, {}, defaultdict(lambda: defaultdict(list))
    for table in source['files']:
        raw = (pack_path / 'files' / table).read_bytes()
        if table not in groups:
            payloads[table] = raw
            continue
        payloads[table], table_plans[table] = append_display_rows(raw, core.sha(raw), groups[table])
        plan = table_plans[table]
        for remap in plan['remaps']:
            scene, obj, node = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', remap['nodeId']).groups()
            scene_remaps[scene][int(obj)].append({**remap, 'nodeIndex': int(node), 'table': table})
    root = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')
    manifest_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    manifest = core.read_json(manifest_path)
    scene_reports = {}
    for scene, mutations in scene_remaps.items():
        original = (root / scene).read_bytes()
        core.require(core.sha(original) == manifest[scene]['sha256'], 'Original scene changed: ' + scene)
        asset = next(o.assets_file for o in UnityPy.load(original).objects)
        before = {k: o.get_raw_data() for k, o in asset.objects.items()}
        expected = {}
        for pid, remaps in mutations.items():
            table = remaps[0]['table']
            core.require(all(r['table'] == table for r in remaps), 'Mixed component tables')
            plan = table_plans[table]
            expected[pid] = patch_speech(before[pid], objects[f'{scene}:{pid}']['sha256'], decoder,
                                         remaps, plan['originalRows'], plan['originalRows'] + plan['appendedRows'])
            asset.objects[pid].set_raw_data(expected[pid])
        rebuilt = asset.save()
        reread = next(o.assets_file for o in UnityPy.load(rebuilt).objects)
        core.require(set(reread.objects) == set(before), 'Native object inventory changed')
        for pid, obj in reread.objects.items():
            core.require(obj.get_raw_data() == expected.get(pid, before[pid]), 'Unexpected native object mutation')
        payloads[scene] = rebuilt
        scene_reports[scene] = {'sourceSha256': core.sha(original), 'sha256': core.sha(rebuilt),
                                'changedObjects': sorted(expected), 'verifiedObjects': len(before)}
    payloads['sharedassets0.assets'] = font_bytes
    report = {'status': 'complete Russian dialogue candidate; native layout/progression and release review pending',
              'sourceFingerprint': source['fingerprint'], 'locale': 'ru',
              'inputs': {str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in
                        [layout_path, candidate / 'patch.json', pack_path / 'pack.json', objects_path, schema_path,
                         manifest_path, Path(__file__).resolve(), core.PROJECT / 'helltaker_localization/dialogue_rows.py',
                         core.PROJECT / 'helltaker_localization/dialogue_scene.py']},
              'tables': table_plans, 'scenes': scene_reports,
              'files': {p: {'sha256': core.sha(blob), 'sourceSha256': source['files'][p]['sha256']
                            if p in source['files'] else manifest[p]['sha256']} for p, blob in payloads.items()},
              'counts': {'tables': len(source['files']), 'scenes': len(scene_reports),
                         'remappedBodyNodes': len(layout['layouts']), 'preservedAnomalousOrProtectedNodes': len(layout['preservedNodes'])},
              'limits': ['Logical Unicode and native rich-text sizes; HarfBuzz measurements do not certify Unity fit.',
                         'Header/choice fit and bold rendering pending; no native runtime acceptance.',
                         'Not installable through the draft table-pack installer; requires multi-file guarded installation.',
                         'No branch outcomes, speaker controls, menu text, textures or original game files changed.']}
    output.mkdir(parents=True)
    for path, blob in payloads.items():
        core.atomic_write(output / 'files' / path, blob)
    core.atomic_write(output / 'candidate.json', core.json_bytes(report))
    return report['counts']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(build(args.candidate, args.output))
