#!/usr/bin/env python3
"""Read-only inventory of animation events and incoming custom component references.

This supports reachability review; it does not prove dynamic reachability or absence
of reflection, native Unity messages, or references in unparsed component types.
"""
import argparse
import hashlib
import json
from pathlib import Path

import UnityPy


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def references(value, path=''):
    if isinstance(value, dict):
        if set(value) == {'fileId', 'pathId'}:
            yield path, value
        else:
            for key, child in value.items():
                yield from references(child, f'{path}.{key}' if path else key)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from references(child, f'{path}[{i}]')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root', type=Path, required=True)
    ap.add_argument('--scenes', type=Path, required=True)
    ap.add_argument('--inventory', type=Path, default=Path('evidence/unity-discovery-v2'))
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.data_root.resolve(), args.output.resolve()
    if root == output or root in output.parents or output.exists():
        raise ValueError('Choose a new evidence path outside game data')
    manifest_path = args.inventory / 'source-files.json'
    manifest = json.loads(manifest_path.read_text())
    for relative, info in manifest.items():
        path = root / relative
        if root not in path.resolve().parents:
            raise ValueError('Source manifest escapes game data')
        if digest(path.read_bytes()) != info['sha256']:
            raise ValueError('Source file changed: ' + relative)
    env = UnityPy.load(str(root))
    assets = {Path(o.assets_file.name).name: o.assets_file for o in env.objects}
    objects_path = args.scenes / 'objects.json'
    decoded = json.loads(objects_path.read_text())
    raw_objects = {f'{Path(o.assets_file.name).name}:{o.path_id}': o for o in env.objects}
    for row in decoded:
        if digest(raw_objects[row['id']].get_raw_data()) != row['sha256']:
            raise ValueError('Decoded source object changed: ' + row['id'])
    goals = {o['id'] for o in decoded if o['class'] == 'GoalSprite'}
    incoming, unresolved, clips = [], [], []
    for row in decoded:
        asset = row['id'].rsplit(':', 1)[0]
        for field, ref in references(row['fields']):
            if not ref['pathId']:
                continue
            target_asset = asset
            if ref['fileId']:
                externals = assets[asset].externals
                index = ref['fileId'] - 1
                if not 0 <= index < len(externals):
                    unresolved.append({'id': row['id'], 'field': field, 'reference': ref})
                    continue
                target_asset = Path(externals[index].path.replace('\\', '/')).name
            target = f'{target_asset}:{ref["pathId"]}'
            if target in goals:
                incoming.append({'id': row['id'], 'class': row['class'],
                                 'field': field, 'target': target})
    for obj in sorted(env.objects, key=lambda x: (x.assets_file.name, x.path_id)):
        if obj.type.name != 'AnimationClip':
            continue
        tree = obj.read_typetree(check_read=True)
        clips.append({'id': f'{Path(obj.assets_file.name).name}:{obj.path_id}',
                      'name': tree['m_Name'], 'sha256': digest(obj.get_raw_data()),
                      'events': tree['m_Events']})
    result = {'schemaVersion': 1, 'status': 'static-entrypoint-inventory',
              'UnityPy': UnityPy.__version__,
              'sourceObjectsSha256': digest(objects_path.read_bytes()),
              'sourceManifestSha256': digest(manifest_path.read_bytes()),
              'verifiedSourceFiles': len(manifest),
              'scriptSha256': digest(Path(__file__).read_bytes()),
              'counts': {'customComponents': len(decoded), 'goalComponents': len(goals),
                         'incomingGoalReferences': len(incoming), 'animationClips': len(clips),
                         'animationEvents': sum(len(c['events']) for c in clips),
                         'unresolvedExternalReferences': len(unresolved)},
              'incomingGoalReferences': incoming, 'animationClips': clips,
              'unresolvedExternalReferences': unresolved,
              'boundary': 'All decoded custom PPtr fields and all native AnimationClip events; excludes dynamic references and UnityEvents in other native/framework components. No global reachability claim.',
              'gameWrites': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result['counts']))


if __name__ == '__main__':
    main()
