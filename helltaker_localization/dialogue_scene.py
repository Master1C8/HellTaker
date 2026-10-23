"""Patch reviewed GoalSprite speech-index arrays without rewriting other fields."""
import copy
import struct
from . import core


def patch_speech(raw, expected_sha256, decoder, remaps, original_rows, compiled_rows):
    core.require(core.sha(raw) == expected_sha256, 'Source GoalSprite changed')
    core.require(type(original_rows) is int and type(compiled_rows) is int
                 and 0 < original_rows < compiled_rows, 'Invalid compiled row counts')
    core.require(remaps and len({r['nodeIndex'] for r in remaps}) == len(remaps), 'Unique node remaps required')
    start = (32 + struct.unpack_from('<i', raw, 28)[0] + 3) & ~3
    before, end = decoder.fields(raw, start, 'GoalSprite')
    core.require(end == len(raw), 'Unconsumed GoalSprite bytes')
    core.require(decoder.schema('GoalSprite')['baseType'] == 'UnityEngine.MonoBehaviour', 'Unexpected GoalSprite inheritance')
    position = start
    spans = {}
    for field in decoder.schema('GoalSprite')['fields']:
        if field['attributes'] != 'Public':
            continue
        if field['name'] != 'dialogueArray':
            _, position = decoder.read(raw, position, field['type'])
            continue
        core.require(field['type'] == 'dialogueElement[]', 'Dialogue schema changed')
        count = struct.unpack_from('<i', raw, position)[0]
        position += 4
        schema = decoder.schema('dialogueElement')
        core.require(schema['baseType'] == 'System.Object', 'Unexpected dialogue inheritance')
        for index in range(count):
            for child in schema['fields']:
                if child['attributes'] != 'Public':
                    continue
                begin = position
                _, position = decoder.read(raw, position, child['type'])
                if child['name'] == 'talkText':
                    core.require(child['type'] == 'Int32[]', 'Speech index schema changed')
                    spans[index] = (begin, position)
        position = (position + 3) & ~3
    core.require(position == len(raw), 'Field locator did not consume object')
    expected = copy.deepcopy(before)
    patches = []
    for remap in remaps:
        index, old, new = remap['nodeIndex'], remap['expectedIndices'], remap['compiledIndices']
        core.require(type(index) is int and index in spans, 'Unknown dialogue node')
        core.require(1 <= len(old) <= 2 and all(type(i) is int and 0 <= i < original_rows for i in old),
                     'Invalid original speech indices or choice sentinel')
        core.require(before['dialogueArray'][index]['talkText'] == old, 'Expected speech indices changed')
        core.require(1 <= len(new) <= 2 and all(type(i) is int and original_rows <= i < compiled_rows for i in new),
                     'Compiled speech indices outside appended rows')
        begin, end = spans[index]
        patches.append((begin, end, struct.pack('<i' + 'i' * len(new), len(new), *new)))
        expected['dialogueArray'][index]['talkText'] = list(new)
    result = raw
    for begin, end, value in sorted(patches, reverse=True):
        result = result[:begin] + value + result[end:]
    decoded, end = decoder.fields(result, start, 'GoalSprite')
    core.require(end == len(result) and decoded == expected, 'Speech remap read-back mismatch')
    return result
