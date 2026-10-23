#!/usr/bin/env python3
"""Verify native serialization without modifying installed or preview files.

Rebuild each serialized file in memory, reload it, and compare all original
object payloads, class/type/script identities, and external references. This
does not establish a localized patch, image replacement or runtime acceptance.
"""
import argparse
import hashlib
import json
from pathlib import Path

import UnityPy


def sha(data):
    return hashlib.sha256(data).hexdigest()


def metadata(asset):
    return {'version': list(asset.version), 'format': int(asset.header.version),
            'externals': [(x.path, str(x.guid), x.type) for x in asset.externals],
            'types': [(x.class_id, x.script_type_index,
                       str(x.script_id), str(x.old_type_hash)) for x in asset.types]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.data_root.resolve(), args.output.resolve()
    if output.exists() or output == root or root in output.parents:
        raise ValueError('Choose a new output outside game data')
    env = UnityPy.load(str(root))
    assets = {o.assets_file.name: o.assets_file for o in env.objects}
    rows, failures = [], []
    for name, asset in sorted(assets.items()):
        row = {'asset': name, 'objects': len(asset.objects)}
        try:
            if tuple(asset.version[:3]) != (2019, 2, 9):
                raise ValueError('Unsupported Unity version')
            raw_objects = {k: (o.class_id, o.type_id, sha(o.get_raw_data()))
                           for k, o in asset.objects.items()}
            before_metadata = metadata(asset)
            rebuilt = asset.save()
            after_env = UnityPy.load(rebuilt)
            after = next(o.assets_file for o in after_env.objects)
            after_objects = {k: (o.class_id, o.type_id, sha(o.get_raw_data()))
                             for k, o in after.objects.items()}
            if raw_objects != after_objects:
                raise ValueError('Object payload/identity mismatch')
            if before_metadata != metadata(after):
                raise ValueError('Serialized metadata/reference mismatch')
            path = root / Path(name).name
            if not path.exists():
                path = root / 'Resources' / Path(name).name
            source = path.read_bytes()
            row.update({'status': 'passed', 'sourceSha256': sha(source),
                        'rebuiltSha256': sha(rebuilt), 'fileBytesExact': source == rebuilt,
                        'objectsAndMetadataExact': True})
        except Exception as err:
            row.update({'status': 'failed', 'error': type(err).__name__ + ': ' + str(err)})
            failures.append(name)
        rows.append(row)
    report = {'schemaVersion': 1, 'UnityPy': UnityPy.__version__,
              'status': 'passed' if not failures else 'failed',
              'serializedFiles': len(rows), 'objects': len(env.objects),
              'exactFileCount': sum(r.get('fileBytesExact', False) for r in rows),
              'failures': failures, 'files': rows, 'gameWrites': False,
              'boundary': 'In-memory no-op serialization only; no translated asset or real renderer is tested.',
              'scriptSha256': sha(Path(__file__).read_bytes())}
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
