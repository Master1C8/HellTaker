#!/usr/bin/env python3
"""Read-only, version-bound discovery of Helltaker's serialized Unity resources.

Requires UnityPy 1.25.4. Initial renderer values are candidates, not a claim
that they remain visible at runtime. Custom MonoBehaviour payloads and artwork
remain separate review surfaces. Never writes to the game data directory.
"""
import argparse
import collections
import hashlib
import json
import struct
from pathlib import Path

import UnityPy


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def ui_text(raw):
    """2019.2 legacy UI.Text layout; reject events or unknown trailing fields.

    MonoBehaviour header, Graphic material/color/raycast/cull event, FontData,
    then m_Text. All offsets remain relative to this exact object payload.
    """
    name_size = struct.unpack_from('<i', raw, 28)[0]
    if not 0 <= name_size <= len(raw) - 32:
        raise ValueError('Invalid MonoBehaviour name size')
    graphic = (32 + name_size + 3) & ~3
    event_count = struct.unpack_from('<i', raw, graphic + 32)[0]
    if event_count != 0:
        raise ValueError('Nonempty cull event requires a complete event parser')
    text_offset = graphic + 92
    length = struct.unpack_from('<i', raw, text_offset)[0]
    start = text_offset + 4
    end = start + length
    if length < 0 or ((end + 3) & ~3) != len(raw) or any(raw[end:]):
        raise ValueError('UI.Text payload does not match the pinned layout')
    text = raw[start:end].decode('utf-8', errors='strict')
    font_file, font_path = struct.unpack_from('<iq', raw, graphic + 36)
    return {'field': 'm_Text', 'offset': text_offset, 'utf8Bytes': length,
            'text': text, 'font': {'fileId': font_file, 'pathId': font_path},
            'fontSize': struct.unpack_from('<i', raw, graphic + 48)[0],
            'fontStyle': struct.unpack_from('<i', raw, graphic + 52)[0],
            'fontDataRawSha256': sha(raw[graphic + 36:text_offset]),
            'protectedPrefixSha256': sha(raw[:text_offset])}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.data_root.resolve(), args.output.resolve()
    if root == output or root in output.parents:
        raise ValueError('Output must be outside game data')
    if output.exists():
        raise ValueError('Output already exists; retain previous discovery evidence')
    env = UnityPy.load(str(root))
    objects, texts, textures, fonts, failures = [], [], [], [], []
    classes = collections.Counter()
    source_files = {}
    for obj in sorted(env.objects, key=lambda o: (o.assets_file.name, o.path_id)):
        if tuple(obj.version[:3]) != (2019, 2, 9):
            raise ValueError('Unsupported Unity version: ' + str(obj.version))
        asset = Path(obj.assets_file.name).name
        source_path = root / asset
        if not source_path.exists():
            source_path = root / 'Resources' / asset
        if not source_path.exists():
            raise ValueError('Cannot map source file: ' + obj.assets_file.name)
        relative = source_path.relative_to(root).as_posix()
        if relative not in source_files:
            source_files[relative] = {'sha256': sha(source_path.read_bytes()),
                                      'bytes': source_path.stat().st_size}
        raw = obj.get_raw_data()
        row = {'id': f'{relative}:{obj.path_id}', 'asset': relative,
               'pathId': obj.path_id, 'type': obj.type.name,
               'bytes': len(raw), 'sha256': sha(raw)}
        kind = obj.type.name
        try:
            if kind == 'MonoBehaviour':
                head = obj.parse_monobehaviour_head()
                script = head.m_Script.deref().read()
                kind = (script.m_Namespace + '.' if script.m_Namespace else '') + script.m_ClassName
                row['scriptClass'] = kind
                row['scriptAssembly'] = script.m_AssemblyName
                row['gameObject'] = {'fileId': head.m_GameObject.m_FileID,
                                     'pathId': head.m_GameObject.m_PathID}
                if kind == 'UnityEngine.UI.Text':
                    text = ui_text(raw)
                    text.update({'id': row['id'] + ':m_Text', 'asset': relative,
                                 'pathId': obj.path_id, 'renderer': kind,
                                 'classification': 'initial-display-value; runtime overwrite review pending',
                                 'gameObject': row['gameObject']})
                    texts.append(text)
            elif kind == 'TextMesh':
                tree = obj.read_typetree(check_read=True)
                texts.append({'id': row['id'] + ':m_Text', 'asset': relative,
                              'pathId': obj.path_id, 'renderer': kind,
                              'field': 'm_Text', 'text': tree['m_Text'],
                              'classification': 'initial-display-value; runtime overwrite review pending'})
            elif kind == 'Texture2D':
                data = obj.read()
                textures.append({'id': row['id'], 'name': data.m_Name,
                                 'width': data.m_Width, 'height': data.m_Height,
                                 'format': int(data.m_TextureFormat),
                                 'classification': 'artwork text review pending'})
            elif kind == 'Font':
                tree = obj.read_typetree(check_read=True)
                fonts.append({'id': row['id'], 'name': tree.get('m_Name'),
                              'fontNames': tree.get('m_FontNames'),
                              'fallbackFonts': tree.get('m_FallbackFonts'),
                              'fields': sorted(tree)})
        except Exception as err:
            failures.append({'id': row['id'], 'type': kind,
                             'error': type(err).__name__ + ': ' + str(err)})
        classes[kind] += 1
        objects.append(row)
    # Include streamed resources and managed assemblies in the pinned graph.
    for path in sorted(root.rglob('*')):
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            if relative not in source_files:
                source_files[relative] = {'sha256': sha(path.read_bytes()),
                                          'bytes': path.stat().st_size}
    output.mkdir(parents=True)
    for name, data in [('objects', objects), ('initial-text', texts),
                       ('textures', textures), ('fonts', fonts), ('failures', failures),
                       ('source-files', source_files)]:
        dump(output / (name + '.json'), data)
    report = {'schemaVersion': 1, 'game': 'helltaker', 'unityVersion': '2019.2.9f1',
              'sourceDataRoot': str(root), 'UnityPy': UnityPy.__version__,
              'status': 'discovery; not a complete accepted translation inventory',
              'counts': {'objects': len(objects), 'initialText': len(texts),
                         'nonemptyInitialText': sum(bool(t['text']) for t in texts),
                         'textures': len(textures), 'fonts': len(fonts),
                         'failures': len(failures), 'sourceFiles': len(source_files)},
              'classes': dict(sorted(classes.items())),
              'pending': ['Custom MonoBehaviour payload field classification and preserve-exactly manifest',
                          'Initial text runtime-overwrite and external-table correspondence',
                          'Texture/sprite text review and embedded text inventory',
                          'Special-scene dependency reconciliation',
                          'Reinsertion/no-op round trip and final renderer probes'],
              'gameWrites': False,
              'scriptSha256': sha(Path(__file__).read_bytes()),
              'outputHashes': {p.name: sha(p.read_bytes()) for p in sorted(output.glob('*.json'))}}
    dump(output / 'report.json', report)
    print(json.dumps(report['counts']))


if __name__ == '__main__':
    main()
