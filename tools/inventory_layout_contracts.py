"""Inventory pinned native text layout fields; no game writes or runtime acceptance."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import struct
import UnityPy
from helltaker_localization import core
from tools.inventory_unity_assets import ui_text


def font_data(raw):
    field = ui_text(raw)  # Establish the existing pinned payload contract first.
    graphic = (32 + struct.unpack_from('<i', raw, 28)[0] + 3) & ~3
    result = {k: field[k] for k in ('font', 'fontSize', 'fontStyle', 'fontDataRawSha256')}
    for name, offset in [('bestFit', 56), ('alignByGeometry', 72), ('richText', 76)]:
        value = struct.unpack_from('<I', raw, graphic + offset)[0]
        core.require(value in (0, 1), 'Unexpected serialized Boolean/padding: ' + name)
        result[name] = bool(value)
    for name, offset in [('minSize', 60), ('maxSize', 64), ('alignment', 68),
                         ('horizontalOverflow', 80), ('verticalOverflow', 84)]:
        result[name] = struct.unpack_from('<i', raw, graphic + offset)[0]
    result['lineSpacing'] = struct.unpack_from('<f', raw, graphic + 88)[0]
    core.require(result['alignment'] in range(9), 'Unknown text alignment')
    core.require(result['horizontalOverflow'] in (0, 1) and result['verticalOverflow'] in (0, 1), 'Unknown text overflow mode')
    return result


def inventory(root, output):
    root, output = Path(root), Path(output)
    core.require(not output.exists(), 'Retain earlier evidence; choose a new output')
    core.require(root.resolve() not in output.resolve().parents, 'Evidence must stay outside game data')
    files = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    bindings = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/font-bindings.json')['bindings']
    consumers = {x['id']: x for x in core.read_json(core.PROJECT / 'evidence/initial-text-consumers-01.json')['renderers']}
    scenes = defaultdict(list)
    for binding in bindings:
        scenes[binding['id'].split(':')[0]].append(binding)
    rows = []
    for name, selected in sorted(scenes.items()):
        raw = (root / name).read_bytes()
        core.require(core.sha(raw) == files[name]['sha256'], 'Native scene changed: ' + name)
        asset = next(o.assets_file for o in UnityPy.load(raw).objects)
        for binding in selected:
            object_id = int(binding['id'].split(':')[1])
            obj = asset.objects[object_id]
            row = {'id': binding['id'], 'renderer': binding['renderer'], 'font': binding['font'],
                   'sceneSha256': files[name]['sha256'], 'objectSha256': core.sha(obj.get_raw_data())}
            if binding['renderer'] == 'TextMesh':
                row['scope'] = 'Separate 3D numeric renderer; no UI rectangle budget inferred'
                rows.append(row)
                continue
            row['fontData'] = font_data(obj.get_raw_data())
            ref = row['fontData']['font']
            font_file = name if ref['fileId'] == 0 else Path(asset.externals[ref['fileId'] - 1].path).name
            core.require(binding['font'] == f"{font_file}:{ref['pathId']}", 'Font binding changed')
            go_id = obj.parse_monobehaviour_head().m_GameObject.path_id
            go = asset.objects[go_id].read_typetree()
            rects = []
            for component in go['m_Component']:
                pointer = component['component']
                core.require(pointer['m_FileID'] == 0, 'External GameObject component needs explicit resolution')
                candidate = asset.objects[pointer['m_PathID']]
                if candidate.type.name == 'RectTransform':
                    rects.append(candidate)
            core.require(len(rects) == 1, 'Expected one text RectTransform')
            rect = rects[0].read_typetree()
            row['gameObject'] = {'id': go_id, 'name': go['m_Name'], 'activeSelf': bool(go['m_IsActive'])}
            row['rectangle'] = {'id': rects[0].path_id, 'rawSha256': core.sha(rects[0].get_raw_data()),
                                **{key: rect[key] for key in ('m_AnchorMin', 'm_AnchorMax', 'm_SizeDelta', 'm_Pivot', 'm_Father', 'm_LocalScale', 'm_LocalRotation')}}
            fixed = rect['m_AnchorMin'] == rect['m_AnchorMax']
            row['serializedLocalSize'] = rect['m_SizeDelta'] if fixed else None
            row['budgetStatus'] = 'fixed-anchor local size; runtime pixel adjustment and font metrics unverified' if fixed else 'stretched anchors; parent/Canvas evaluation required'
            consumer = consumers[binding['id'] + ':m_Text']
            core.require(consumer['rawSha256'] == row['objectSha256'], 'Consumer evidence changed')
            row['consumers'] = consumer['directConsumers']
            row['initialCategory'] = consumer['category']
            rows.append(row)
    ui = [r for r in rows if r['renderer'] == 'UnityEngine.UI.Text']
    def counts(key):
        return dict(Counter(str(r['fontData'][key]) for r in ui))
    summary = {'renderers': len(rows), 'uiText': len(ui), 'textMesh': len(rows) - len(ui),
               'fixedAnchor': sum(r['serializedLocalSize'] is not None for r in ui),
               'fontSizes': counts('fontSize'), 'bestFit': counts('bestFit'),
               'richText': counts('richText'), 'horizontalOverflow': counts('horizontalOverflow'),
               'verticalOverflow': counts('verticalOverflow'),
               'fontBindings': dict(Counter(r['font'] for r in rows))}
    report = {'status': 'static-native-layout-inventory; no runtime acceptance', 'summary': summary,
              'rows': rows, 'recipeSha256': core.sha(Path(__file__).read_bytes()),
              'inputs': {p: core.sha((core.PROJECT / p).read_bytes()) for p in
                         ['evidence/unity-discovery-v2/source-files.json', 'evidence/unity-discovery-v2/font-bindings.json', 'evidence/initial-text-consumers-01.json']},
              'limits': ['No viewport/Canvas evaluation or runtime font fallback measurement.',
                         'Fixed-anchor size is a local rectangle, not proof of available rendered pixels.',
                         'External source-row to consumer bindings and actual dialogue composition must be joined separately.',
                         'Read-only original scene scan; no texture, engine or translation changes.']}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inventory(args.data_root, args.output)))
