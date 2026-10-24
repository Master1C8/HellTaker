"""Compile logical dialogue blocks into a font-bound, row-preserving carrier.

No installation or runtime acceptance. The caller supplies verified consumer
budgets. All blocks share one glyph pool; final shared metrics revalidate every
block before any result is returned. Overflow rejects the complete compilation.
"""
from io import BytesIO
from copy import deepcopy
import math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from . import core
from .display_layout import fit_block, LayoutOverflow
from .display_baking import ClusterPool, bake_clusters, raster_width_bound
from .dialogue_rows import append_display_rows


def _outlines(font):
    result={}
    for name,glyph in font.getGlyphSet().items():
        pen=RecordingPen();glyph.draw(pen);result[name]=pen.value
    return result


def compile_blocks(blocks, target_bytes, donor_bytes, locale, budgets,
                   native_size=36, *, native_sizes=None, line_limits=None, font_family=None):
    """Compile all consumers into one shared pool before serializing any table."""
    core.require(type(native_size) is int and native_size>0,'Explicit positive native font size required')
    core.require(font_family is None or (isinstance(font_family, str) and bool(font_family.strip())),
                 'Explicit font family must be nonempty')
    ordered_nodes = [b['nodeId'] for b in blocks]
    nodes = set(ordered_nodes)
    core.require(blocks and len(nodes)==len(blocks),'Unique nonempty consumer identities required')
    core.require(set(budgets)==nodes,'Consumer budget coverage differs')
    native_sizes = native_sizes if native_sizes is not None else dict.fromkeys(ordered_nodes,native_size)
    line_limits = line_limits if line_limits is not None else dict.fromkeys(ordered_nodes,2)
    core.require(set(native_sizes)==nodes and all(type(n) is int and n>0 for n in native_sizes.values()),
                 'Native font-size coverage differs')
    core.require(set(line_limits)==nodes and all(type(n) is int and n in (1,2) for n in line_limits.values()),
                 'Native line-limit coverage differs')
    target=TTFont(BytesIO(target_bytes));donor=TTFont(BytesIO(donor_bytes))
    original_outlines=_outlines(target);original_metrics=dict(target['hmtx'].metrics)
    original_cmaps=[dict(t.cmap) for t in target['cmap'].tables if t.isUnicode()]
    pool=ClusterPool(target);prepared=[];encoded={};layouts={};parts_by_node={}
    for original in blocks:
        block=deepcopy(original);node=block['nodeId']
        node_size=native_sizes[node]
        core.require('displayFontSize' not in block,'Logical blocks must not inject size markup')
        core.require(all(not any(c in r['text'] for c in '<>{}') for r in block['records']),
                     'Unsupported markup or dynamic placeholder in shaped block')
        def raster_check(layout):
            trial=TTFont(BytesIO(target_bytes));trial_pool=ClusterPool(trial)
            for line in layout['lines']:
                if not line['logical']:
                    continue  # A protected blank consumes a native slot but has no outline.
                parts=bake_clusters(trial,donor,line,0xE100,node_size,trial_pool,
                                    display_scale=layout['budget']['font_size_px']/node_size)
                if raster_width_bound(parts,trial['head'].unitsPerEm,node_size)>layout['budget']['width_px']:
                    raise LayoutOverflow('Baked raster width exceeds consumer budget')
        layout=fit_block(block['records'],donor_bytes,locale,budgets[node],max_lines=line_limits[node],validate_layout=raster_check)
        block['lines']=layout['lines'];prepared.append(block);layouts[node]=layout
        encoded[node]=[];parts_by_node[node]=[]
        for line in layout['lines']:
            if not line['logical']:
                encoded[node].append('');parts_by_node[node].append([])
                continue
            parts=bake_clusters(target,donor,line,0xE100,node_size,pool,
                                display_scale=layout['budget']['font_size_px']/node_size)
            encoded[node].append(''.join(chr(p['codepoint']) for p in parts));parts_by_node[node].append(parts)
            low=min([p['bounds'][1] for p in parts]+[math.floor(line['inkBoundsPx'][1]*target['head'].unitsPerEm/node_size)])
            high=max([p['bounds'][3] for p in parts]+[math.ceil(line['inkBoundsPx'][3]*target['head'].unitsPerEm/node_size)])
            target['hhea'].ascent=max(target['hhea'].ascent,high)
            target['hhea'].descent=min(target['hhea'].descent,low)
    cell=(target['hhea'].ascent-target['hhea'].descent+target['hhea'].lineGap)/target['head'].unitsPerEm*native_size
    # Later blocks may expand shared font metrics: validate earlier blocks again.
    for node,layout in layouts.items():
        node_cell=cell*native_sizes[node]/native_size
        if node_cell*len(layout['lines'])>layout['budget']['height_px']:
            raise LayoutOverflow('Final shared font metrics exceed consumer height: '+node)
        for parts in parts_by_node[node]:
            if raster_width_bound(parts,target['head'].unitsPerEm,native_sizes[node])>layout['budget']['width_px']:
                raise LayoutOverflow('Final baked raster exceeds consumer width: '+node)
    target['OS/2'].sTypoAscender=max(target['OS/2'].sTypoAscender,target['hhea'].ascent)
    target['OS/2'].sTypoDescender=min(target['OS/2'].sTypoDescender,target['hhea'].descent)
    target['OS/2'].usWinAscent=max(target['OS/2'].usWinAscent,target['hhea'].ascent)
    target['OS/2'].usWinDescent=max(target['OS/2'].usWinDescent,-target['hhea'].descent)
    family=font_family if font_family is not None else 'VN Compiled '+locale
    copyright_text='\n'.join(dict.fromkeys(filter(None,[target['name'].getDebugName(0),donor['name'].getDebugName(0)])))
    for record in target['name'].names:
        value={0:copyright_text,1:family,4:family,6:family.replace(' ',''),16:family}.get(record.nameID)
        if value is not None:record.string=value.encode(record.getEncoding())
    if 'DSIG' in target:del target['DSIG']
    target['maxp'].recalc(target);target['hhea'].recalc(target)
    target.recalcTimestamp=False;target.recalcBBoxes=False
    buffer=BytesIO();target.save(buffer);font=buffer.getvalue();reread=TTFont(BytesIO(font))
    after=_outlines(reread)
    core.require(all(after[k]==v for k,v in original_outlines.items()),'Original font outlines changed')
    core.require(all(reread['hmtx'][k]==v for k,v in original_metrics.items()),'Original font advances changed')
    new_cmaps=[t.cmap for t in reread['cmap'].tables if t.isUnicode()]
    core.require(len(new_cmaps)==len(original_cmaps) and all(all(new.get(cp)==name for cp,name in old.items()) for old,new in zip(original_cmaps,new_cmaps)),'Original cmap changed')
    for rows in parts_by_node.values():
        for parts in rows:
            for part in parts:
                name=reread.getBestCmap().get(part['codepoint'])
                core.require(name==part['glyph'] and reread['hmtx'][name][0]==part['advance'],'Encoded glyph readback mismatch')
    metadata=dict(locale=locale,targetFontSha256=core.sha(target_bytes),donorFontSha256=core.sha(donor_bytes),
                nativeFontSize=native_size,finalLineCell=cell,layouts=layouts,
                fontMetrics={k:getattr(reread['hhea'],k) for k in ('ascent','descent','lineGap')},
                status='static shaped carrier and font verified; native composition unverified')
    metadata.update(nativeSizes=native_sizes,lineLimits=line_limits,
                    clusterPool={'unique':len(pool.entries),'occurrences':pool.occurrences})
    return prepared,encoded,font,metadata


def compile_carrier(table, expected_sha256, blocks, target_bytes, donor_bytes,
                    locale, budgets, native_size=36):
    core.require(core.sha(table)==expected_sha256,'Source table changed')
    core.split_table(table)
    prepared,encoded,font,metadata=compile_blocks(blocks,target_bytes,donor_bytes,locale,budgets,native_size)
    carrier,plan=append_display_rows(table,expected_sha256,prepared,encoded_lines=encoded,font_sha256=core.sha(font))
    plan.update(metadata)
    return carrier,font,plan
