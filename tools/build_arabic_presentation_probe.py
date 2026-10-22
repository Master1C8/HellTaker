#!/usr/bin/env python3
"""Build a diagnostic presentation-form sample; never a translated release.

Use the existing localization Python environment containing python-bidi.
ICU letter shaping preserves marks; this probe does not establish mark placement,
automatic wrapping, fallback identity, or suitability for final locale packaging.
"""
from pathlib import Path
import argparse
import ctypes as C
import hashlib
import importlib.metadata
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from bidi.algorithm import get_display


def shape(text):
    icu = C.CDLL('/usr/lib/libicucore.A.dylib')
    function = icu.u_shapeArabic
    function.argtypes = [C.POINTER(C.c_uint16), C.c_int32, C.POINTER(C.c_uint16),
                         C.c_int32, C.c_uint32, C.POINTER(C.c_int32)]
    function.restype = C.c_int32
    raw = text.encode('utf-16-le')
    source = (C.c_uint16 * (len(raw) // 2)).from_buffer_copy(raw)
    output = (C.c_uint16 * (len(source) * 2 + 32))()
    error = C.c_int32(0)
    # U_SHAPE_LETTERS_SHAPE; logical order, variable length, unchanged digits.
    length = function(source, len(source), output, len(output), 8, C.byref(error))
    if error.value > 0:
        raise RuntimeError('ICU shaping failed: ' + str(error.value))
    logical_shaped = C.string_at(output, length * 2).decode('utf-16-le')
    version = (C.c_uint8 * 4)()
    icu.u_getVersion(version)
    return get_display(logical_shaped, base_dir='R'), logical_shaped, list(version)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Choose a new output directory')
    logical = 'العربية لا لَا عَرَبِيّ — Helltaker'
    visual, shaped, version = shape(logical)
    source = core.validate_source(core.read_json(core.SOURCE))
    key = 'local/m1.json:L0020'
    authored = {'locale': 'ar', 'sourceFingerprint': source['fingerprint'],
                'translations': {key: {'sourceSha256': source['records'][key]['sourceSha256'],
                                       'text': visual}}}
    result = core.build_pack(source, 'ar', args.output, authored, 'probe')
    core.verify_pack(args.output)
    report = {'status': 'diagnostic-only; runtime review required', 'logical': logical,
              'logicalShaped': shaped, 'visualPayload': visual, 'sourceRecord': key,
              'icuVersion': version, 'icuOptions': 8,
              'bidiVersion': importlib.metadata.version('python-bidi'), 'baseDirection': 'R',
              'packFingerprint': result['fingerprint'],
              'builderSha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'limitations': ['No line-wrap handling', 'No rich-text handling',
                              'Mark positioning and loaded font identity unverified'],
              'reference': 'https://unicode-org.github.io/icu-docs/apidoc/dev/icu4c/ushape_8h.html'}
    (args.output / 'shaping-probe.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
