#!/usr/bin/env python3
"""Decode Helltaker custom scene fields from actual managed field metadata.

No game assemblies are executed. Reject unknown types, bounds and unconsumed
payloads. The resulting graph retains branch indices, array order, pointers
and service strings; it is discovery evidence, not editorial acceptance.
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


class Decoder:
    def __init__(self, rows):
        self.types = collections.defaultdict(list)
        for row in rows:
            self.types[row['name']].append(row)
        self.native_refs = {
            'UnityEngine.GameObject', 'UnityEngine.Animator', 'UnityEngine.Transform',
            'UnityEngine.RectTransform', 'UnityEngine.AudioClip', 'UnityEngine.AudioSource',
            'UnityEngine.Sprite', 'UnityEngine.SpriteRenderer', 'UnityEngine.BoxCollider2D',
            'UnityEngine.Collider2D', 'UnityEngine.Rigidbody2D', 'UnityEngine.LineRenderer',
            'UnityEngine.UI.Text', 'UnityEngine.UI.Image'}

    def schema(self, name):
        rows = self.types[name]
        if len(rows) != 1:
            raise ValueError('Missing or ambiguous metadata type: ' + name)
        return rows[0]

    def is_reference(self, name):
        if name in self.native_refs:
            return True
        visited = set()
        while name in self.types:
            if name in visited:
                raise ValueError('Cyclic base types')
            visited.add(name)
            name = self.schema(name)['baseType']
            if name in ('UnityEngine.MonoBehaviour', 'UnityEngine.ScriptableObject'):
                return True
        return False

    def read(self, raw, position, typename, align_bool=True):
        if typename.endswith('[]'):
            count = struct.unpack_from('<i', raw, position)[0]
            position += 4
            if not 0 <= count <= len(raw) - position:
                raise ValueError('Array bounds')
            rows = []
            for _ in range(count):
                value, position = self.read(raw, position, typename[:-2], align_bool=False)
                rows.append(value)
            return rows, (position + 3) & ~3
        if self.is_reference(typename):
            file_id, path_id = struct.unpack_from('<iq', raw, position)
            return {'fileId': file_id, 'pathId': path_id}, position + 12
        if typename == 'String':
            size = struct.unpack_from('<i', raw, position)[0]
            end = position + 4 + size
            if size < 0 or end > len(raw):
                raise ValueError('String bounds')
            return raw[position + 4:end].decode('utf-8'), (end + 3) & ~3
        if typename == 'Boolean':
            value = raw[position]
            if value not in (0, 1):
                raise ValueError('Invalid serialized Boolean')
            end = position + 1
            return bool(value), (end + 3) & ~3 if align_bool else end
        if typename in ('Int32', 'Single', 'UnityEngine.LayerMask'):
            return struct.unpack_from('<f' if typename == 'Single' else '<i', raw, position)[0], position + 4
        if typename == 'UnityEngine.Vector3':
            return list(struct.unpack_from('<3f', raw, position)), position + 12
        return self.fields(raw, position, typename)

    def fields(self, raw, position, typename):
        row = self.schema(typename)
        values = {}
        base = row['baseType']
        if base not in ('System.Object', 'UnityEngine.MonoBehaviour'):
            if base not in self.types:
                raise ValueError('Unsupported serialized base: ' + str(base))
            values, position = self.fields(raw, position, base)
        for field in row['fields']:
            if field['attributes'] != 'Public':
                if any(a.endswith('SerializeField') for a in field['customAttributes']):
                    raise ValueError('Private SerializeField requires explicit handling')
                continue
            value, position = self.read(raw, position, field['type'])
            if field['name'] in values:
                raise ValueError('Hidden inherited field requires an explicit field locator')
            values[field['name']] = value
        return values, position


def strings(value, path=''):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from strings(item, f'{path}[{i}]')
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, path + ('.' if path else '') + key)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root', type=Path, required=True)
    ap.add_argument('--metadata', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.data_root.resolve(), args.output.resolve()
    if output.exists() or output == root or root in output.parents:
        raise ValueError('Choose a new output outside game data')
    decoder = Decoder(json.loads(args.metadata.read_text()))
    env = UnityPy.load(str(root))
    objects, text_fields, failures = [], [], []
    for obj in sorted(env.objects, key=lambda o: (o.assets_file.name, o.path_id)):
        if obj.type.name != 'MonoBehaviour':
            continue
        head = obj.parse_monobehaviour_head()
        script = head.m_Script.deref().read()
        if script.m_AssemblyName != 'Assembly-CSharp.dll':
            continue
        identity = Path(obj.assets_file.name).name + ':' + str(obj.path_id)
        try:
            if tuple(obj.version[:3]) != (2019, 2, 9):
                raise ValueError('Unsupported Unity version')
            raw = obj.get_raw_data()
            name_size = struct.unpack_from('<i', raw, 28)[0]
            start = (32 + name_size + 3) & ~3
            values, end = decoder.fields(raw, start, script.m_ClassName)
            if end != len(raw):
                raise ValueError(f'Unconsumed bytes: {len(raw) - end}')
            objects.append({'id': identity, 'class': script.m_ClassName,
                            'sha256': sha(raw), 'bytes': len(raw), 'fields': values})
            for field, value in strings(values):
                text_fields.append({'id': identity + ':' + field, 'class': script.m_ClassName,
                                    'field': field, 'value': value,
                                    'classification': 'runtime-role review pending; preserve until resolved'})
        except Exception as err:
            failures.append({'id': identity, 'class': script.m_ClassName,
                             'error': type(err).__name__ + ': ' + str(err)})
    output.mkdir(parents=True)
    for name, value in [('objects', objects), ('string-fields', text_fields), ('failures', failures)]:
        (output / (name + '.json')).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    report = {'schemaVersion': 1, 'status': 'decoded-role-review-pending' if not failures else 'failed',
              'objectsDecoded': len(objects), 'stringFields': len(text_fields),
              'failures': len(failures), 'gameWrites': False,
              'metadataSha256': sha(args.metadata.read_bytes()),
              'scriptSha256': sha(Path(__file__).read_bytes())}
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
