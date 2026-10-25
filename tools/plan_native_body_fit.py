"""Reflow plain legacy UI.Text carriers using the bound Canvas raster scale.

Authored wording and font bytes remain unchanged. This is a static model;
the resulting candidate still requires native screenshot acceptance.
"""
import argparse
import copy
import ctypes as C
from io import BytesIO
import math
from pathlib import Path
import struct

import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_layout import line_breaks, measure
from helltaker_localization.display_shaping import IcuBidi, shape_runs


def sentence_breaks(text, locale):
    """Prefer locale-aware complete sentences when two physical lines are needed."""
    icu = IcuBidi()
    lib = icu.lib
    lib.ubrk_open.argtypes = [C.c_int32,C.c_char_p,C.POINTER(C.c_uint16),C.c_int32,C.POINTER(C.c_int32)]
    lib.ubrk_open.restype = C.c_void_p
    for name in ('ubrk_first','ubrk_next'):
        getattr(lib,name).argtypes = [C.c_void_p]
        getattr(lib,name).restype = C.c_int32
    lib.ubrk_close.argtypes,lib.ubrk_close.restype = [C.c_void_p],None
    raw = text.encode('utf-16-le')
    units = (C.c_uint16*(len(raw)//2)).from_buffer_copy(raw)
    error = C.c_int32()
    handle = lib.ubrk_open(3,locale.encode('ascii'),units,len(units),C.byref(error))
    try:
        icu.check(error)
        if not handle:
            raise MemoryError('Cannot allocate sentence iterator')
        result = set()
        offset = lib.ubrk_first(handle)
        while offset != -1:
            result.add(offset)
            offset = lib.ubrk_next(handle)
        return result
    finally:
        if handle:
            lib.ubrk_close(handle)


class RasterAdvances:
    def __init__(self, data):
        face = TTFont(BytesIO(data))
        self.upem = face['head'].unitsPerEm
        self.advances = {cp: face['hmtx'][name][0] for cp, name in face.getBestCmap().items()}
        face.close()

    def width(self, text, size, scale):
        # Dynamic-font raster size is integral. Cover both neighbors when the
        # scaled font size is fractional; do not assume a rounding tie rule.
        raster_sizes = {max(1, math.floor(size * scale)), max(1, math.ceil(size * scale))}
        return max(sum(math.floor(self.advances[ord(ch)] * raster / self.upem + .5)
                       for ch in text) for raster in raster_sizes)


def canvas_contract(data_root, row, viewport, cache):
    scene = row['id'].split(':')[0]
    if scene not in cache:
        raw = (data_root / scene).read_bytes()
        core.require(core.sha(raw) == row['sceneSha256'], 'Original scene changed')
        cache[scene] = {o.path_id: o for o in UnityPy.load(raw).objects}
    objects = cache[scene]
    parent = row['rectangle']['m_Father']['m_PathID']
    while parent:
        tree = objects[parent].read_typetree()
        go = objects[tree['m_GameObject']['m_PathID']].read_typetree()
        components = [objects[c['component']['m_PathID']] for c in go['m_Component']]
        if any(o.type.name == 'Canvas' for o in components):
            canvas = next(o for o in components if o.type.name == 'Canvas').read_typetree()
            core.require(canvas['m_RenderMode'] == 0, 'Only bound screen-space overlay Canvas is modeled')
            scalers = []
            for obj in components:
                if obj.type.name != 'MonoBehaviour':
                    continue
                script = obj.read(check_read=False).m_Script.read()
                if script.m_ClassName == 'CanvasScaler' and script.m_AssemblyName == 'UnityEngine.UI.dll':
                    scalers.append(obj)
            core.require(len(scalers) == 1, 'Unique native CanvasScaler required')
            obj = scalers[0]
            raw = obj.get_raw_data()
            header = obj.read_typetree(check_read=False)
            core.require(header['m_Name'] == '' and header['m_Enabled'] == 1 and len(raw) == 76,
                         'Enabled bound CanvasScaler serialization required')
            mode, ppu, factor, width, height, match_mode, match, unit, dpi, sprite_dpi, dynamic = struct.unpack('<iffffififff', raw[32:])
            core.require(mode == 1 and match_mode == 0 and match == 0 and width > 0,
                         'Only source-bound scale-with-screen-size width matching is modeled')
            return {'scene': scene, 'canvasScaler': obj.path_id, 'rawSha256': core.sha(raw),
                    'referenceResolution': [width, height], 'viewport': list(viewport),
                    'scale': viewport[0] / width, 'serializedCanvasScale': tree['m_LocalScale'],
                    'mode': 'ScaleWithScreenSize; width match; runtime owns root Canvas scale'}
        core.require(tree['m_LocalScale'] == {'x': 1.0, 'y': 1.0, 'z': 1.0}, 'Unmodeled non-Canvas ancestor scale')
        parent = tree['m_Father']['m_PathID']
    raise ValueError('No bound CanvasScaler for dialogue renderer')


def reflow(records, font, locale, model, scale):
    def line(record, start, end, size):
        text = record['text'].encode('utf-16-le')[2*start:2*end].decode('utf-16-le')
        shaped = shape_runs(record['text'], font, locale, (start, end))
        metrics = measure(shaped, font, size)
        raster_width = model.width(text, size, scale)
        if metrics['widthPx'] > 960 or metrics['inkHeightPx'] > 60 or raster_width > 960 * scale:
            return None
        return {'sourceId': record['id'], 'logical': text, 'startUtf16': start, 'endUtf16': end,
                'shapingSha256': core.fingerprint(shaped), **metrics, 'nativeRasterWidthPx': raster_width}
    for size in (36, 34, 32, 30, 28):
        if len(records) == 2:
            lines = [line(r, 0, len(r['text'].encode('utf-16-le'))//2, size) for r in records]
            if all(x is not None for x in lines):
                return lines, size
        else:
            core.require(len(records) == 1, 'Native consumer has one or two source records')
            record = records[0]
            end = len(record['text'].encode('utf-16-le'))//2
            single = line(record, 0, end, size)
            if single is not None:
                return [single], size
            candidates = []
            preferred = sentence_breaks(record['text'],locale)
            for split in line_breaks(record['text'], locale):
                if not 0 < split < end:
                    continue
                first, second = line(record, 0, split, size), line(record, split, end, size)
                if first is not None and second is not None:
                    widths = [first['nativeRasterWidthPx'], second['nativeRasterWidthPx']]
                    candidates.append((0 if split in preferred else 1, max(widths),
                                       abs(widths[0]-widths[1]), -split, [first, second]))
            if candidates:
                # Enumerate every ICU-legal two-line split at this size. Keep
                # minimal line count, complete sentences, then balanced widths; never split a final
                # closing punctuation mark away from its legal preceding span.
                return min(candidates, key=lambda x: x[:4])[4], size
    raise ValueError('No permitted plain-text carrier fits the native raster model')



def is_orphan_tail(block, locale, model, size, scale):
    """A lone short tail inside one sentence is a greedy-wrap artifact."""
    if len(block['records']) != 1 or len(block['lines']) != 2:
        return False
    first, last = block['lines']
    if len(last['logical'].strip().split()) != 1:
        return False
    if first['endUtf16'] in sentence_breaks(block['records'][0]['text'], locale):
        return False
    widths = [model.width(part['logical'], size, scale) for part in (first, last)]
    return widths[1] < widths[0] * .25


def plan(layout_path, font_path, data_root, viewport):
    old = core.read_json(layout_path)
    for name, digest in old['inputs'].items():
        core.require(core.sha((core.PROJECT/name).read_bytes()) == digest, 'Layout input changed: '+name)
    font = font_path.read_bytes()
    extension = core.read_json(core.PROJECT / old['fontExtension'])
    core.require(core.sha(font) == extension['fonts']['sharedassets0.assets:358']['fontSha256'], 'Bound font differs')
    rows = {r['id']: r for r in core.read_json(core.PROJECT/'evidence/native-layout-inventory-01.json')['rows']}
    result = copy.deepcopy(old)
    model, cache, contracts, changed, unmodeled = RasterAdvances(font), {}, {}, {}, []
    for node, block in result['layouts'].items():
        if block['bodyStyleOverride'] is not None:
            unmodeled.append(node)
            continue
        row = rows[block['renderer']]
        core.require(row['fontData']['fontStyle'] == 0, 'Only normal legacy body style is modeled')
        core.require(row['fontData']['fontSize'] == 36 and
                     row['serializedLocalSize'] == {'x':960.0,'y':120.0} and
                     row['rectangle']['m_LocalScale'] == {'x':1.0,'y':1.0,'z':1.0},
                     'Bound unscaled 960x120 body renderer required')
        if row['id'] not in contracts:
            contracts[row['id']] = canvas_contract(data_root, row, viewport, cache)
        scale = contracts[row['id']]['scale']
        size = block['budget']['font_size_px']
        overflow = any(model.width(line['logical'], size, scale) > 960*scale for line in block['lines'])
        orphan = is_orphan_tail(block, old['locale'], model, size, scale)
        if not overflow and not orphan:
            continue
        lines, size = reflow(block['records'], font, old['locale'], model, scale)
        changed[node] = {'oldLines': block['lines'], 'newLines': lines,
                         'oldSize': block['budget']['font_size_px'], 'newSize': size,
                         'reasons': [name for name, applies in [('raster-overflow', overflow), ('single-unit-orphan-tail', orphan)] if applies]}
        block['lines'] = lines
        block['budget']['font_size_px'] = size
        block['usedHeightPx'] = len(lines)*60
        block['fitting'] = {'method': 'Native raster advances plus outline/ink bound; all legal one/two-line paths',
                            'allowedSizes': [36,34,32,30,28], 'maxLines': 2,
                            'scope': 'Largest supplied size; minimal lines, complete-sentence boundaries then balanced widths. Native acceptance pending.'}
    result['inputs'].update({str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in
                             [layout_path, font_path, Path(__file__).resolve()]})
    result['nativeRasterCorrection'] = {'baseLayout': str(layout_path.relative_to(core.PROJECT)),
        'fontSha256': core.sha(font), 'authoredWordingChanged': False, 'fontBytesChanged': False,
        'texturesChanged': False, 'canvasContracts': contracts, 'changedNodes': changed,
        'unmodeledStyleOverrides': unmodeled, 'status': 'Static correction; native screenshot acceptance pending',
        'reference': 'https://docs.unity.cn/2019.2/Documentation/ScriptReference/CharacterInfo-advance.html'}
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('layout','font','data-root','output'):
        ap.add_argument('--'+name, type=Path, required=True)
    args = ap.parse_args()
    core.require(not args.output.exists(), 'New correction output required')
    report = plan(args.layout.resolve(), args.font.resolve(), args.data_root.resolve(), (1280,720))
    core.atomic_write(args.output, core.json_bytes(report))
    print({'locale':report['locale'], 'changedNodes':len(report['nativeRasterCorrection']['changedNodes'])})
