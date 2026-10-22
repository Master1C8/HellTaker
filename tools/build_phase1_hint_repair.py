#!/usr/bin/env python3
"""Disable the invalid off-board phase-one hint in an isolated candidate payload.

This is an original-scene repair, not a translation or runtime acceptance.
"""
import argparse
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import UnityPy
from tools.inventory_unity_assets import sha
from tools.verify_unity_roundtrip import metadata

PROJECT = Path(__file__).resolve().parents[1]
IL_SHA = '69a1cedd8c67db38ffd22be3934b4f6be63433a64aad274b693615319aba5e2e'


def build(root, output):
    root, output = root.resolve(), output.resolve()
    if output.exists() or PROJECT / 'build' not in output.parents or root in output.parents:
        raise ValueError('Choose a new output under build/, outside input data')
    manifest = json.loads((PROJECT / 'evidence/unity-discovery-v2/source-files.json').read_text())
    inputs, loaded = {}, {}

    def load(name):
        if name not in loaded:
            raw = (root / name).read_bytes()
            if sha(raw) != manifest[name]['sha256']:
                raise ValueError('Original source mismatch: ' + name)
            inputs[name] = sha(raw)
            loaded[name] = {o.path_id: o for o in UnityPy.load(raw).objects}
        return loaded[name]

    def resolve(obj, ref):
        name = next(n for n, objects in loaded.items() if any(obj is o for o in objects.values()))
        if ref['m_FileID']:
            name = Path(obj.assets_file.externals[ref['m_FileID'] - 1].path).name
        return load(name)[ref['m_PathID']]

    il_path = PROJECT / 'evidence/scene-fields-v2/all-game-qualified-v2.il.txt'
    if sha(il_path.read_bytes()) != IL_SHA:
        raise ValueError('Reviewed IL changed')
    assembly_name = 'Managed/Assembly-CSharp.dll'
    assembly = (root / assembly_name).read_bytes()
    if sha(assembly) != '19da36048bcae55786e097ad2901ed4cab1937a9268628095218bfb9733819f7':
        raise ValueError('Reviewed assembly changed')
    inputs[assembly_name] = sha(assembly)
    settings = load('globalgamemanagers')
    input_managers = [o.read_typetree() for o in settings.values() if o.type.name == 'InputManager']
    assert len(input_managers) == 1
    axes = [a for a in input_managers[0]['m_Axes'] if a['m_Name'] in ('Horizontal', 'Vertical')]
    assert len(axes) == 6 and all(a['type'] in (0, 2) for a in axes)
    scene = load('level21')
    decoded_path = PROJECT / 'evidence/scene-fields-v2/objects.json'
    decoded = json.loads(decoded_path.read_text())
    rows = {r['id']: r for r in decoded if r['id'].startswith('level21:')}
    for row in rows.values():
        if sha(scene[int(row['id'].split(':')[1])].get_raw_data()) != row['sha256']:
            raise ValueError('Decoded source object mismatch')
    player, hint, pause = [rows[k]['fields'] for k in ('level21:886', 'level21:909', 'level21:885')]
    assert player['will'] == 21 and pause['DLC'] and pause['hint']['pathId'] == 62
    assert not any(r['class'].startswith('secret_') for r in rows.values())
    assert hint['txtDir'] == '/localHM/hm_1.json'
    assert len(hint['dialogueArray']) == 1
    assert hint['dialogueArray'][0]['talkText'] == [11] and hint['dialogueArray'][0]['name'] == 10

    def position(go_id):
        position = [0.0, 0.0]
        while go_id:
            go = scene[go_id].read_typetree()
            assert go['m_IsActive']
            transforms = [scene[c['component']['m_PathID']] for c in go['m_Component']
                          if scene[c['component']['m_PathID']].type.name == 'Transform']
            assert len(transforms) == 1
            t = transforms[0].read_typetree()
            assert t['m_LocalRotation'] == dict(x=0.0, y=0.0, z=0.0, w=1.0)
            assert t['m_LocalScale'] == dict(x=1.0, y=1.0, z=1.0)
            position = [position[i] + t['m_LocalPosition'][axis] for i, axis in enumerate(('x', 'y'))]
            parent = t['m_Father']
            assert parent['m_FileID'] == 0
            go_id = scene[parent['m_PathID']].read_typetree()['m_GameObject']['m_PathID'] if parent['m_PathID'] else 0
        return position

    start, destination = position(65), position(62)
    assert start == [0.5, -1.0] and destination == [25.5, -1.0]
    boxes = [scene[x].read_typetree() for x in (500, 501)]
    assert all(b['m_Enabled'] and b['m_IsTrigger'] and b['m_Offset'] == dict(x=0.0, y=0.0) for b in boxes)
    horizontal_overlap = sum(b['m_Size']['x'] / 2 for b in boxes)
    assert abs(destination[0] - start[0]) - horizontal_overlap > player['will']
    animator = scene[604]
    assert animator.read_typetree()['m_ApplyRootMotion'] is False
    override = resolve(animator, animator.read_typetree()['m_Controller'])
    ot = override.read_typetree()
    controller = resolve(override, ot['m_Controller'])
    overrides = {id(resolve(override, c['m_OriginalClip'])): resolve(override, c['m_OverrideClip']) for c in ot['m_Clips']}
    clips = []
    for ref in controller.read_typetree()['m_AnimationClips']:
        clip = resolve(controller, ref)
        clip = overrides.get(id(clip), clip)
        tree = clip.read_typetree()
        assert not tree['m_Events']
        assert all(b['typeID'] == 212 and b['path'] == 0 for b in tree['m_ClipBindingConstant']['genericBindings'])
        clips.append(dict(name=tree['m_Name'], sha256=sha(clip.get_raw_data())))

    asset = scene[62].assets_file
    original_metadata = metadata(asset)
    original = {pid: (o.class_id, o.type_id, o.get_raw_data()) for pid, o in scene.items()}
    old_tree = scene[62].read_typetree()
    target_tree = copy.deepcopy(old_tree)
    assert target_tree['m_IsActive'] == 1
    target_tree['m_IsActive'] = 0
    scene[62].save_typetree(target_tree)
    payload = asset.save()
    reopened = {o.path_id: o for o in UnityPy.load(payload).objects}
    assert metadata(reopened[62].assets_file) == original_metadata
    assert set(reopened) == set(scene)
    for pid, obj in reopened.items():
        cls, typ, raw = original[pid]
        assert (obj.class_id, obj.type_id) == (cls, typ)
        if pid != 62:
            assert obj.get_raw_data() == raw
        else:
            assert obj.read_typetree() == target_tree
            new_raw = obj.get_raw_data()
            assert len(raw) == len(new_raw)
            assert [(a, b) for a, b in zip(raw, new_raw) if a != b] == [(1, 0)]
    for name, digest in inputs.items():
        assert sha((root / name).read_bytes()) == digest
    output.mkdir(parents=True)
    (output / 'level21').write_bytes(payload)
    assert (output / 'level21').read_bytes() == payload
    report = dict(schemaVersion=1, status='candidate; static checks passed; runtime pending',
                  inputs=inputs, recipeSha256=sha(Path(__file__).read_bytes()), reviewedIlSha256=IL_SHA,
                  decodedObjectsSha256=sha(decoded_path.read_bytes()), outputSha256=sha(payload),
                  changedObject='level21:62', changedField='m_IsActive', before=1, after=0,
                  verifiedObjects=len(reopened), allOtherObjectsByteExact=True,
                  texturesUnchanged=True, sourceWrites=False, translationChanges=False,
                  ordinaryMovementBound=dict(start=start, hint=destination, initialWill=player['will'],
                                             requiredHorizontalTravel=abs(destination[0]-start[0])-horizontal_overlap,
                                             inputAxes=axes,
                                             effectivePlayerClips=clips),
                  limits=['Bound assumes normal cardinal input, serialized initial state and inspected game code.',
                          'Not proof about external modifications, engine bugs or arbitrary coroutine manipulation.',
                          'Disabling a GameObject also skips its Start; in-game neighboring behavior is unverified.'])
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.data_root, args.output), indent=2))
