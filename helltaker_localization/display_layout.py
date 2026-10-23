"""Bounded logical-line layout for the approved build-time display compiler.

Budget values are explicit caller inputs, not guessed native Unity metrics.
No source rewriting, font baking, game writes or release acceptance occurs here.
"""
import ctypes as C
import math
from dataclasses import dataclass
import uharfbuzz as hb
from .display_shaping import IcuBidi, shape_runs, LOCALES, PARAGRAPH_SEPARATORS


class LayoutOverflow(ValueError):
    """Valid logical text cannot fit the supplied display budget."""


@dataclass(frozen=True)
class LayoutBudget:
    width_px: float
    height_px: float
    line_height_px: float
    font_size_px: float

    def validate(self):
        if any(not math.isfinite(value) or value <= 0 for value in
               (self.width_px, self.height_px, self.line_height_px, self.font_size_px)):
            raise ValueError('Layout budget must contain finite positive values')


def line_breaks(text, locale):
    """Return ICU legal line boundaries as UTF-16 offsets, including the end."""
    icu = IcuBidi()
    lib = icu.lib
    lib.ubrk_open.argtypes = [C.c_int32, C.c_char_p, C.POINTER(C.c_uint16), C.c_int32, C.POINTER(C.c_int32)]
    lib.ubrk_open.restype = C.c_void_p
    for name in ('ubrk_first', 'ubrk_next'):
        getattr(lib, name).argtypes = [C.c_void_p]
        getattr(lib, name).restype = C.c_int32
    lib.ubrk_close.argtypes, lib.ubrk_close.restype = [C.c_void_p], None
    raw = text.encode('utf-16-le')
    units = (C.c_uint16 * (len(raw) // 2)).from_buffer_copy(raw)
    error = C.c_int32()
    handle = lib.ubrk_open(2, locale.encode('ascii'), units, len(units), C.byref(error))
    try:
        icu.check(error)
        if not handle:
            raise MemoryError('Cannot allocate ICU line iterator')
        result = []
        offset = lib.ubrk_first(handle)
        while offset != -1:
            result.append(offset)
            offset = lib.ubrk_next(handle)
        if result[-1] != len(units):
            raise ValueError('Line iterator omitted paragraph end')
        return result
    finally:
        if handle:
            lib.ubrk_close(handle)


def measure(shaped, font_bytes, font_size):
    font = hb.Font(hb.Face(font_bytes))
    font.scale = (shaped['unitsPerEm'], shaped['unitsPerEm'])
    cursor = 0
    left = right = 0
    top = bottom = 0
    for run in shaped['runsInVisualOrder']:
        for glyph in run['glyphs']:
            if glyph['advance'][0] < 0 or glyph['advance'][1] != 0:
                raise ValueError('Unsupported non-horizontal glyph advance')
            extents = font.get_glyph_extents(glyph['glyphId'])
            if extents:
                x = cursor + glyph['offset'][0] + extents.x_bearing
                y = glyph['offset'][1] + extents.y_bearing
                left = min(left, x, x + extents.width)
                right = max(right, x, x + extents.width)
                top = max(top, y, y + extents.height)
                bottom = min(bottom, y, y + extents.height)
            cursor += glyph['advance'][0]
    scale = font_size / shaped['unitsPerEm']
    return {'widthPx': (max(right, cursor) - left) * scale,
            'inkHeightPx': (top - bottom) * scale,
            'inkBoundsPx': [left * scale, bottom * scale, right * scale, top * scale],
            'advancePx': cursor * scale}


def layout_block(records, font_bytes, locale, budget):
    """Compose all ordered records; reject overflow instead of dropping a record.

    Each record is an explicit paragraph/line break supplied by the native consumer.
    Every candidate with a feasible suffix is measured; widths need not be monotonic.
    Long unbreakable runs are rejected, never forcibly split or transliterated.
    """
    budget.validate()
    if locale not in LOCALES:
        raise ValueError('Unsupported layout locale')
    if not records or len({record['id'] for record in records}) != len(records):
        raise ValueError('Nonempty unique ordered source records required')
    lines = []
    for record in records:
        text = record['text']
        if any(c in text for c in PARAGRAPH_SEPARATORS):
            raise ValueError('Record contains an unmodeled paragraph separator')
        raw = text.encode('utf-16-le')
        if not raw:
            lines.append({'sourceId': record['id'], 'logical': '', 'startUtf16': 0, 'endUtf16': 0})
        else:
            breaks = line_breaks(text, locale)
            # Find a minimum-line path through all legal boundaries. Shaping can
            # make widths non-monotonic; a greedy longest-fitting prefix could
            # reject a block even when a shorter first line lets the rest fit.
            paths = {breaks[-1]: []}
            for start in reversed(breaks[:-1]):
                candidates = []
                for end in breaks:
                    if end <= start or end not in paths:
                        continue
                    shaped = shape_runs(text, font_bytes, locale, (start, end))
                    metrics = measure(shaped, font_bytes, budget.font_size_px)
                    if metrics['widthPx'] <= budget.width_px and metrics['inkHeightPx'] <= budget.line_height_px:
                        line = {'sourceId': record['id'],
                                'logical': raw[2 * start:2 * end].decode('utf-16-le'),
                                'startUtf16': start, 'endUtf16': end,
                                'shaped': shaped, **metrics}
                        candidates.append(([line] + paths[end], end))
                if candidates:
                    paths[start] = min(candidates, key=lambda item: (len(item[0]), -item[1]))[0]
            if 0 not in paths:
                raise LayoutOverflow('No legal line fits width/ink-height budget: ' + record['id'])
            lines.extend(paths[0])
        if len(lines) * budget.line_height_px > budget.height_px:
            raise LayoutOverflow('Composed dialogue exceeds height budget at record: ' + record['id'])
    return {'status': 'static-budget-passed; native renderer unverified', 'locale': locale,
            'records': records, 'lines': lines, 'budget': vars(budget),
            'usedHeightPx': len(lines) * budget.line_height_px,
            'limits': ['Explicit line-cell budget; actual native baseline/metrics must be bound separately.',
                       'Trailing spaces preserved and measured conservatively.',
                       'Caller must bind this layout to native consumers; this module grants no runtime acceptance.']}


def fit_block(records, font_bytes, locale, budgets, *, max_lines, validate_layout=None):
    """Select the largest supplied size that fits every record and native slot.

    Callers supply measured, consumer-bound budgets and a readability floor by
    enumerating permitted sizes. No binary search or monotonic shaping assumption
    is used. Only geometric overflow is retried; malformed text/font failures
    propagate. Native rendering must still verify the resulting encoded carrier.
    """
    budgets = list(budgets)
    if not budgets or type(max_lines) is not int or max_lines < 1:
        raise ValueError('Explicit nonempty budgets and positive integer max_lines required')
    for budget in budgets:
        budget.validate()
    sizes = [b.font_size_px for b in budgets]
    if sizes != sorted(set(sizes), reverse=True):
        raise ValueError('Candidate font sizes must be unique and strictly descending')
    if len({(b.width_px, b.height_px) for b in budgets}) != 1:
        raise ValueError('Candidate budgets must share the same consumer rectangle')
    attempts = []
    for budget in budgets:
        try:
            result = layout_block(records, font_bytes, locale, budget)
            if len(result['lines']) > max_lines:
                raise LayoutOverflow(f"Native explicit line limit exceeded: {len(result['lines'])} > {max_lines}")
            if validate_layout is not None:
                validate_layout(result)
        except LayoutOverflow as error:
            attempts.append({'fontSizePx': budget.font_size_px, 'status': 'rejected', 'reason': str(error)})
            continue
        attempts.append({'fontSizePx': budget.font_size_px, 'status': 'selected'})
        result['fitting'] = {'attempts': attempts, 'maxLines': max_lines,
                             'allowedSizes': sizes,
                             'scope': 'Largest fitting supplied size; no native acceptance or readability approval.'}
        return result
    raise LayoutOverflow('No permitted size fits the complete block: ' + repr(attempts))
