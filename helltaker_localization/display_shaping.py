"""Build-time bidi/shaping foundation; not yet a layout compiler or release path.

ICU resolves directional runs in visual order; HarfBuzz consumes each run in
logical order with its resolved direction. Source text is never rewritten.
ICU C API: https://unicode-org.github.io/icu-docs/apidoc/released/icu4c/ubidi_8h.html
"""
import ctypes as C
import hashlib
import uharfbuzz as hb
from fontTools.unicodedata import script

LOCALES = {'ar': ('rtl', 'Arab'), 'fa': ('rtl', 'Arab'),
           'he': ('rtl', 'Hebr'), 'hi': ('ltr', 'Deva'), 'th': ('ltr', 'Thai'),
           'ru': ('ltr', 'Cyrl'), 'fr': ('ltr', 'Latn'), 'es': ('ltr', 'Latn'), 'es-419': ('ltr', 'Latn'), 'de': ('ltr', 'Latn'), 'it': ('ltr', 'Latn'), 'pt-BR': ('ltr', 'Latn'), 'nl': ('ltr', 'Latn'), 'pl': ('ltr', 'Latn'), 'cs': ('ltr', 'Latn'), 'ro': ('ltr', 'Latn'), 'hu': ('ltr', 'Latn'), 'tr': ('ltr', 'Latn'),
           'id': ('ltr', 'Latn'), 'fil': ('ltr', 'Latn'), 'sw': ('ltr', 'Latn'),
           'vi': ('ltr', 'Latn'), 'uk': ('ltr', 'Cyrl'), 'bg': ('ltr', 'Cyrl'),
           'sr': ('ltr', 'Cyrl'), 'el': ('ltr', 'Grek'), 'zh': ('ltr', 'Hani'),
           'zh-TW': ('ltr', 'Hani'), 'ja': ('ltr', 'Hani'), 'ko': ('ltr', 'Hang')}

SCRIPT_SETS = {'ja': frozenset(('Latn', 'Hani', 'Hira', 'Kana'))}

PARAGRAPH_SEPARATORS = '\n\r\v\f\x85\u2028\u2029\x1c\x1d\x1e'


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
            'ubidi_setLine': ([C.c_void_p, C.c_int32, C.c_int32, C.c_void_p,
                               C.POINTER(C.c_int32)], None),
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

    def runs(self, text, base_direction, line_range=None):
        if base_direction not in ('ltr', 'rtl'):
            raise ValueError('Explicit base direction required')
        if any(c in text for c in PARAGRAPH_SEPARATORS):
            raise ValueError('Single paragraph required; line layout is not implemented here')
        raw = text.encode('utf-16-le')
        if not raw:
            return []
        units = (C.c_uint16 * (len(raw) // 2)).from_buffer_copy(raw)
        first, limit = line_range if line_range is not None else (0, len(units))
        if not 0 <= first < limit <= len(units):
            raise ValueError('Invalid UTF-16 line range')
        # Reject boundaries inside a surrogate pair before calling native code.
        raw[:2 * first].decode('utf-16-le')
        raw[2 * first:2 * limit].decode('utf-16-le')
        handle = self.lib.ubidi_open()
        if not handle:
            raise MemoryError('Cannot allocate ICU bidi state')
        line = None
        try:
            error = C.c_int32()
            self.lib.ubidi_setPara(handle, units, len(units), int(base_direction == 'rtl'), None, C.byref(error))
            self.check(error)
            selected = handle
            if line_range is not None:
                line = self.lib.ubidi_open()
                if not line:
                    raise MemoryError('Cannot allocate ICU line state')
                self.lib.ubidi_setLine(handle, first, limit, line, C.byref(error))
                self.check(error)
                selected = line
            count = self.lib.ubidi_countRuns(selected, C.byref(error))
            self.check(error)
            runs = []
            coverage = []
            for index in range(count):
                start, length = C.c_int32(), C.c_int32()
                direction = self.lib.ubidi_getVisualRun(selected, index, C.byref(start), C.byref(length))
                if direction not in (0, 1) or length.value <= 0:
                    raise ValueError('Unexpected ICU visual run')
                start.value += first
                end = start.value + length.value
                logical = raw[2 * start.value:2 * end].decode('utf-16-le')
                runs.append({'startUtf16': start.value, 'endUtf16': end,
                             'direction': 'rtl' if direction else 'ltr', 'logical': logical})
                coverage.extend(range(start.value, end))
            if sorted(coverage) != list(range(first, limit)):
                raise ValueError('Directional runs do not cover the original paragraph exactly')
            return runs
        finally:
            if line:
                self.lib.ubidi_close(line)
            self.lib.ubidi_close(handle)


def script_runs(run, primary_script, allowed_scripts=None):
    """Split one bidi run without dropping common/inherited characters.

    The bounded donor contract permits Latin plus the locale script. Common and
    inherited characters follow the preceding explicit script, or the next one
    at a leading boundary. Unsupported scripts fail rather than guessing fonts.
    """
    text = run['logical']
    kinds = [script(c) for c in text]
    strong = [k for k in kinds if k not in ('Zyyy', 'Zinh')]
    allowed = allowed_scripts if allowed_scripts is not None else ('Latn', primary_script)
    if any(k not in allowed for k in strong):
        raise ValueError('Unsupported script in locale shaping run')
    current = strong[0] if strong else primary_script
    resolved = []
    for kind in kinds:
        if kind not in ('Zyyy', 'Zinh'):
            current = kind
        resolved.append(current)
    parts = []
    start = 0
    while start < len(text):
        end = start + 1
        while end < len(text) and resolved[end] == resolved[start]:
            end += 1
        first = run['startUtf16'] + len(text[:start].encode('utf-16-le')) // 2
        limit = first + len(text[start:end].encode('utf-16-le')) // 2
        parts.append(dict(startUtf16=first, endUtf16=limit, logical=text[start:end],
                          direction=run['direction'], script=resolved[start]))
        start = end
    return list(reversed(parts)) if run['direction'] == 'rtl' else parts


def shape_runs(text, font_bytes, locale, line_range=None):
    if locale not in LOCALES:
        raise ValueError('Unsupported shaping locale')
    direction, primary = LOCALES[locale]
    icu = IcuBidi()
    bidi_runs = icu.runs(text, direction, line_range)
    runs = [part for run in bidi_runs for part in script_runs(run, primary, SCRIPT_SETS.get(locale))]
    face = hb.Face(font_bytes)
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    for run in runs:
        buffer = hb.Buffer()
        buffer.add_str(run['logical'])
        buffer.guess_segment_properties()
        buffer.script = run['script']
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
    return {'logical': text, 'locale': locale, 'baseDirection': direction,
            'fontSha256': hashlib.sha256(font_bytes).hexdigest(), 'unitsPerEm': face.upem,
            'versions': icu.versions, 'runsInVisualOrder': runs,
            'status': 'static-directional-shaping-only; layout and runtime pending'}


def shape_arabic_runs(text, font_bytes, locale, line_range=None):
    """Compatibility entry point for the original Arabic/Persian contract."""
    if locale not in ('ar', 'fa'):
        raise ValueError('Only Arabic/Persian shaping is implemented in this entry point')
    return shape_runs(text, font_bytes, locale, line_range)
