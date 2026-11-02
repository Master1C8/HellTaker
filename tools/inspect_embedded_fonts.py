#!/usr/bin/env python3
"""Read embedded SFNT fonts without loading Unity or changing game files.

This bounded static probe does not resolve serialized font bindings, fallback,
texture fonts, text-bearing images or actual renderer behavior.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path


def inspect_sfnt(data, base):
    count = struct.unpack_from('>H', data, base + 4)[0]
    if not 5 <= count <= 80 or base + 12 + count * 16 > len(data):
        return None
    tables = {}
    for index in range(count):
        tag, _, offset, length = struct.unpack_from('>4sIII', data, base + 12 + index * 16)
        if base + offset + length > len(data):
            return None
        tables[tag] = (base + offset, length)
    if not {b'cmap', b'head', b'name'} <= set(tables):
        return None
    names = set()
    offset, length = tables[b'name']
    records, storage = struct.unpack_from('>HH', data, offset + 2)
    for index in range(records):
        platform, _, _, name_id, size, relative = struct.unpack_from('>6H', data, offset + 6 + index * 12)
        if name_id in (1, 2, 4, 6):
            raw = data[offset + storage + relative:offset + storage + relative + size]
            names.add(raw.decode('utf-16-be' if platform in (0, 3) else 'mac_roman', errors='replace'))
    covered, formats = set(), set()
    offset, length = tables[b'cmap']
    records = struct.unpack_from('>H', data, offset + 2)[0]
    for index in range(records):
        platform, encoding, relative = struct.unpack_from('>HHI', data, offset + 4 + index * 8)
        if not (platform == 0 or platform == 3 and encoding in (1, 10)):
            continue
        subtable = offset + relative
        fmt = struct.unpack_from('>H', data, subtable)[0]
        formats.add(fmt)
        if fmt == 4:
            segments = struct.unpack_from('>H', data, subtable + 6)[0] // 2
            ends = subtable + 14
            starts = ends + 2 * segments + 2
            deltas = starts + 2 * segments
            ranges = deltas + 2 * segments
            for segment in range(segments):
                end = struct.unpack_from('>H', data, ends + segment * 2)[0]
                start = struct.unpack_from('>H', data, starts + segment * 2)[0]
                delta = struct.unpack_from('>h', data, deltas + segment * 2)[0]
                relative = struct.unpack_from('>H', data, ranges + segment * 2)[0]
                for char in range(start, min(end + 1, 65535)):
                    if relative:
                        glyph = struct.unpack_from('>H', data, ranges + segment * 2 + relative + (char - start) * 2)[0]
                        mapped = (glyph + delta) & 65535 if glyph else 0
                    else:
                        mapped = (char + delta) & 65535
                    if mapped:
                        covered.add(char)
        elif fmt == 12:
            groups = struct.unpack_from('>I', data, subtable + 12)[0]
            for group in range(groups):
                start, end, glyph = struct.unpack_from('>III', data, subtable + 16 + group * 12)
                covered.update(range(start + (glyph == 0), end + 1))
    sample = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    return {'offset': base, 'names': sorted(names), 'unicodeCmapFormats': sorted(formats),
            'mappedUnicodeCount': len(covered),
            'russianAlphabet': sample,
            'missingRussianAlphabet': ''.join(c for c in sample if ord(c) not in covered),
            'unsupportedCmapFormats': sorted(formats - {4, 12}),
            'tables': {tag.decode('ascii'): {'offset': o - base, 'bytes': n} for tag, (o, n) in tables.items()}}


def inspect_directory(root):
    results = []
    for path in sorted(Path(root).glob('*.assets')):
        raw = path.read_bytes()
        fonts = []
        for match in re.finditer(b'\x00\x01\x00\x00|OTTO|true', raw):
            try:
                font = inspect_sfnt(raw, match.start())
                if font:
                    fonts.append(font)
            except (struct.error, ValueError, UnicodeError):
                continue
        if fonts:
            results.append({'path': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'fonts': fonts})
    return {'schemaVersion': 1, 'locale': 'ru', 'method': 'Read embedded SFNT name and Unicode cmap format 4/12 tables.',
            'scope': 'Raw SFNT scan of *.assets; not a complete Unity asset/font-binding inventory.',
            'runtime': 'not-run', 'fallback': 'unverified', 'fonts': results,
            'limitation': 'Missing embedded glyphs do not prove failed runtime rendering; OS fallback and actual font bindings require a real renderer probe.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = inspect_directory(args.data_root)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'output': args.output, 'fonts': sum(len(x['fonts']) for x in result['fonts'])}))
