#!/usr/bin/env python3
"""Export original textures for offline review; never generate localized artwork."""
import argparse
import hashlib
import json
from pathlib import Path

import UnityPy
from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--discovery', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    report = json.loads((args.discovery / 'report.json').read_text())
    root = Path(report['sourceDataRoot'])
    output = args.output.resolve()
    if output.exists() or root == output or root in output.parents:
        raise ValueError('Choose a new output outside the game')
    expected = json.loads((args.discovery / 'source-files.json').read_text())
    for rel, record in expected.items():
        if hashlib.sha256((root / rel).read_bytes()).hexdigest() != record['sha256']:
            raise ValueError('Source changed: ' + rel)
    env = UnityPy.load(str(root))
    output.mkdir(parents=True)
    (output / 'images').mkdir()
    rows, failures = [], []
    for obj in sorted(env.objects, key=lambda o: (o.assets_file.name, o.path_id)):
        if obj.type.name != 'Texture2D':
            continue
        asset = Path(obj.assets_file.name).name
        data = obj.read()
        row = {'id': f'{asset}:{obj.path_id}', 'name': data.m_Name,
               'width': data.m_Width, 'height': data.m_Height}
        if not data.m_Width or not data.m_Height:
            row['status'] = 'empty-runtime-font-texture'
        else:
            try:
                path = output / 'images' / f'{asset}-{obj.path_id}.png'
                im = data.image
                assert im.size == (data.m_Width, data.m_Height)
                im.save(path)
                row.update({'status': 'exported', 'path': str(path),
                            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
            except Exception as err:
                row.update({'status': 'error', 'error': str(err)})
                failures.append(row)
        rows.append(row)
    exported = [r for r in rows if r['status'] == 'exported']
    # Review sheets show every exported texture. Originals stay at native size.
    (output / 'sheets').mkdir()
    for start in range(0, len(exported), 48):
        sheet = Image.new('RGB', (6 * 210, 8 * 160), '#303039')
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(exported[start:start + 48]):
            x, y = (i % 6) * 210, (i // 6) * 160
            with Image.open(row['path']) as original:
                thumb = original.convert('RGBA')
                thumb.thumbnail((204, 120))
                sheet.paste(thumb, (x + (210 - thumb.width) // 2, y), thumb)
            draw.text((x + 3, y + 121), row['id'].replace('sharedassets', 'sa')[:30], fill='white')
            draw.text((x + 3, y + 136), row['name'][:30], fill='white')
        sheet.save(output / 'sheets' / f'{start // 48 + 1:02d}.png')
    (output / 'manifest.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
    (output / 'ocr-input.json').write_text(json.dumps(exported, ensure_ascii=False, indent=2) + '\n')
    summary = {'textures': len(rows), 'exported': len(exported),
               'emptyRuntimeTextures': sum(r['status'] == 'empty-runtime-font-texture' for r in rows),
               'failures': failures, 'visualReview': 'pending; contact sheets and OCR are discovery aids',
               'sourceManifestSha256': hashlib.sha256((args.discovery / 'source-files.json').read_bytes()).hexdigest(),
               'scriptSha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'gameWrites': False}
    (output / 'report.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'failures'}))


if __name__ == '__main__':
    main()
