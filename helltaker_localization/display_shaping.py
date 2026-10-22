"""Build-time bidi/shaping foundation; not yet a layout compiler or release path.

ICU resolves directional runs in visual order; HarfBuzz consumes each run in
logical order with its resolved direction. Source text is never rewritten.
ICU C API: https://unicode-org.github.io/icu-docs/apidoc/released/icu4c/ubidi_8h.html
"""
import ctypes as C
import hashlib
import uharfbuzz as hb


class IcuBidi:
    def __init__(self):
        # Use the already available macOS ICU, with no guessed fallback library.
        self.lib = C.CDLL('/usr/lib/libicucore.A.dylib')
        signatures = {
            'ubidi_open': ([], C.c_void_p),
            'ubidi_close': ([C.c_void_p], None),
            'ubidi_setPara': ([C.c_void_p, C.POINTER(C.c_uint16), C.c_int32,
                               C.c_uint8, C.POINTER(C.c_uint8), C.POINTER(C.c_int32)], None),
            'ubidi_countRuns': ([C.c_void_p, C.POINTER(C.c_int32)], C.c_int32),
            'ubidi_getVisualRun': ([C.c_void_p, C.c_int32, C.POINTER(C.c_int32),
                                    C.POINTER(C.c_int32)], C.c_int32),
            'u_getVersion': ([C.POINTER(C.c_uint8)], None),
            'u_getUnicodeVersion': ([C.POINTER(C.c_uint8)], None),
        }
        for name, (args, result) in signatures.items():
            function = getattr(self.lib, name)
            function.argtypes, function.restype = args, result
        self.versions = {}
        for key, name in [('icu', 'u_getVersion'), ('unicode', 'u_getUnicodeVersion')]:
            version = (C.c_uint8 * 4)()
            getattr(self.lib, name)(version)
            self.versions[key] = list(version)

    @staticmethod
    def check(error):
        if error.value > 0:
            raise ValueError('ICU bidi error: ' + str(error.value))

    def runs(self, text, base_direction):
        if base_direction not in ('ltr', 'rtl'):
            raise ValueError('Explicit base direction required')
        if any(c in text for c in '\n\r\u2028\u2029'):
            raise ValueError('Single paragraph required; line layout is not implemented here')
        raw = text.encode('utf-16-le')
        if not raw:
            return []
        units = (C.c_uint16 * (len(raw) // 2)).from_buffer_copy(raw)
        handle = self.lib.ubidi_open()
        if not handle:
            raise MemoryError('Cannot allocate ICU bidi state')
        try:
            error = C.c_int32()
            self.lib.ubidi_setPara(handle, units, len(units), int(base_direction == 'rtl'), None, C.byref(error))
            self.check(error)
            count = self.lib.ubidi_countRuns(handle, C.byref(error))
            self.check(error)
            runs = []
            coverage = []
            for index in range(count):
                start, length = C.c_int32(), C.c_int32()
                direction = self.lib.ubidi_getVisualRun(handle, index, C.byref(start), C.byref(length))
                if direction not in (0, 1) or length.value <= 0:
                    raise ValueError('Unexpected ICU visual run')
                end = start.value + length.value
                logical = raw[2 * start.value:2 * end].decode('utf-16-le')
                runs.append({'startUtf16': start.value, 'endUtf16': end,
                             'direction': 'rtl' if direction else 'ltr', 'logical': logical})
                coverage.extend(range(start.value, end))
            if sorted(coverage) != list(range(len(units))):
                raise ValueError('Directional runs do not cover the original paragraph exactly')
            return runs
        finally:
            self.lib.ubidi_close(handle)


def shape_arabic_runs(text, font_bytes, locale):
    if locale not in ('ar', 'fa'):
        raise ValueError('Only Arabic/Persian shaping is implemented in this stage')
    icu = IcuBidi()
    runs = icu.runs(text, 'rtl')
    face = hb.Face(font_bytes)
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    for run in runs:
        buffer = hb.Buffer()
        buffer.add_str(run['logical'])
        buffer.guess_segment_properties()
        buffer.direction = run['direction']
        buffer.language = locale
        hb.shape(font, buffer)
        glyphs = []
        for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
            if info.codepoint == 0:
                raise ValueError('Missing donor glyph; unverified fallback is forbidden')
            offset = len(run['logical'][:info.cluster].encode('utf-16-le')) // 2
            glyphs.append({'glyphId': info.codepoint,
                           'sourceClusterUtf16': run['startUtf16'] + offset,
                           'advance': [position.x_advance, position.y_advance],
                           'offset': [position.x_offset, position.y_offset]})
        run['glyphs'] = glyphs
    return {'logical': text, 'locale': locale, 'baseDirection': 'rtl',
            'fontSha256': hashlib.sha256(font_bytes).hexdigest(), 'unitsPerEm': face.upem,
            'versions': icu.versions, 'runsInVisualOrder': runs,
            'status': 'static-directional-shaping-only; layout and runtime pending'}
