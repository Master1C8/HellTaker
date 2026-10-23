"""Plan appended display rows for the reviewed two-slot GoalSprite consumer.

This creates a separate compiled carrier, never an authored translation pack.
It does not patch scenes or establish native fit. All original rows and indices
remain intact; the caller must apply the returned node remapping transactionally.
"""
from . import core


def append_display_rows(table, expected_sha256, blocks, *, encoded_lines=None, font_sha256=None):
    core.require(core.sha(table) == expected_sha256, 'Source table changed')
    original = core.split_table(table)
    core.require(original, 'Nonempty source table required')
    carrier_prefix = list(original)
    terminator_added = not original[-1][1]
    if terminator_added:
        carrier_prefix[-1] = (original[-1][0], '\r\n')
    core.require(blocks and len({b['nodeId'] for b in blocks}) == len(blocks), 'Unique nonempty node assignments required')
    if encoded_lines is not None:
        core.require(set(encoded_lines) == {b['nodeId'] for b in blocks}, 'Encoded node coverage differs')
        core.require(isinstance(font_sha256, str) and len(font_sha256) == 64 and
                     all(c in '0123456789abcdef' for c in font_sha256), 'Encoded carrier requires a font fingerprint')
    additions, remaps = [], []
    for block in blocks:
        indices, records, lines = block['indices'], block['records'], block['lines']
        size = block.get('displayFontSize')
        core.require(encoded_lines is None or size is None, 'Baked scaling cannot be combined with size markup')
        core.require(size is None or (type(size) is int and 28 <= size <= 36),
                     'Diagnostic font size must be an integer from 28 through 36')
        core.require(1 <= len(indices) <= 2 and len(indices) == len(records), 'Expected one or two original speech slots')
        core.require(all(type(i) is int and 0 <= i < len(original) for i in indices), 'Invalid speech index or choice sentinel')
        core.require([original[i][0] for i in indices] == block['expectedSourceRows'], 'Original speech values changed')
        core.require(len({r['id'] for r in records}) == len(records), 'Duplicate source record identity')
        core.require(1 <= len(lines) <= 2, 'Native consumer supports at most two explicit lines')
        # Validate the line plan against whole logical records, including UTF-16
        # spans. A dropped/reordered suffix or record must not disappear silently.
        cursor = 0
        for record in records:
            raw = record['text'].encode('utf-16-le')
            offset = 0
            consumed = 0
            while cursor < len(lines) and lines[cursor]['sourceId'] == record['id']:
                line = lines[cursor]
                start, end = line['startUtf16'], line['endUtf16']
                core.require(type(start) is int and type(end) is int and start == offset
                             and start <= end <= len(raw) // 2, 'Noncontiguous logical line span')
                core.require(end > start or not raw, 'Unexpected empty span')
                logical = raw[2 * start:2 * end].decode('utf-16-le')
                core.require(line['logical'] == logical, 'Line text differs from logical span')
                if size is not None:
                    core.require('<' not in logical and '>' not in logical,
                                 'Sized diagnostic requires plain logical text')
                core.require(not any(c in logical for c in '\r\n\x00\v\f\u0085\u2028\u2029'),
                             'Embedded row delimiter in display line')
                offset, cursor, consumed = end, cursor + 1, consumed + 1
            core.require(consumed > 0 and offset == len(raw) // 2, 'Incomplete logical record coverage')
        core.require(cursor == len(lines), 'Unexpected or reordered source record')
        new_indices = list(range(len(original) + len(additions), len(original) + len(additions) + len(lines)))
        values = [(f"<size={size}>" + line['logical'] + '</size>')
                  if size is not None else line['logical'] for line in lines]
        if encoded_lines is not None:
            values = encoded_lines[block['nodeId']]
            core.require(len(values) == len(lines) and all(isinstance(v, str) and
                         all(0xE000 <= ord(c) <= 0xF8FF for c in v) for v in values),
                         'Encoded lines must contain only bound BMP PUA clusters')
            core.require(all(bool(v) or not line['logical'] for v, line in zip(values, lines)),
                         'Nonempty logical line lost its display glyphs')
        additions.extend((value, '\r\n') for value in values)
        remaps.append({'nodeId': block['nodeId'], 'expectedIndices': indices, 'compiledIndices': new_indices,
                       'displayFontSize': size,
                       'sourceIds': [record['id'] for record in records], 'lines': [
                           {key: line[key] for key in ('sourceId', 'startUtf16', 'endUtf16', 'logical')} for line in lines]})
        if encoded_lines is not None:
            remaps[-1]['encodedLines'] = list(values)
    payload = core.join_table(carrier_prefix + additions)
    core.require(payload.startswith(table) and core.split_table(payload)[:len(original)] == carrier_prefix,
                 'Original table prefix changed')
    return payload, {'status': 'carrier planned; scene application and native rendering unverified',
                     'sourceSha256': expected_sha256, 'compiledSha256': core.sha(payload),
                     'originalRows': len(original), 'appendedRows': len(additions),
                     'finalSourceRowTerminatorAdded': terminator_added, 'remaps': remaps,
                     **({'displayFontSha256': font_sha256} if encoded_lines is not None else {}),
                     'limits': ['Not a validated translation pack or an installation transaction.',
                                'Caller must bind layout metrics, native object version and all consumers.',
                                'More than two explicit lines requires another supported layout solution.']}
