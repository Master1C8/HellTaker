"""Compile a complete scoped Hebrew draft into native tables, scenes and font.

Header/choice budgets are provisional; this output is a runtime candidate,
not a release or a claim of native visual acceptance.
"""
import argparse
from collections import defaultdict
from io import BytesIO
from pathlib import Path
import re
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_compiler import compile_blocks
from helltaker_localization.display_layout import LayoutBudget
from helltaker_localization.dialogue_rows import append_display_rows
from helltaker_localization.dialogue_scene import patch_speech
from tools.build_dialogue_scope import load_scope, scope_translation
from tools.extract_scene_fields import Decoder

ROOT = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')


def build(corpus_path, pack_path, output):
    corpus_path, pack_path, output = map(Path.resolve, (corpus_path, pack_path, output))
    core.require(not output.exists() and core.PROJECT/'build' in output.parents, 'Choose a new build output')
    source, scope = load_scope()
    corpus = core.read_json(corpus_path)
    core.require(corpus['locale'] == 'he', 'Only the verified Hebrew donor route is supported here')
    glossary_path = core.PROJECT/'data/games/helltaker/locales/he.json'
    core.require(core.sha(glossary_path.read_bytes())==corpus['glossarySha256'], 'Stale corpus glossary')
    core.require(corpus == scope_translation(source, scope, corpus), 'Expected complete scoped draft')
    pack = core.verify_pack(pack_path)
    tables = {p: (pack_path/'files'/p).read_bytes() for p in source['files']}
    for key, record in source['records'].items():
        text = corpus['translations'][key]['text'] if key in corpus['translations'] else record['text']
        core.require(core.split_table(tables[record['path']])[record['line']-1] == (text, record['ending']),
                     'Draft pack/corpus mismatch: '+key)
    bindings_path = core.PROJECT/'evidence/display-consumer-bindings-04.json'
    inventory_path = core.PROJECT/'evidence/native-layout-inventory-01.json'
    objects_path = core.PROJECT/'evidence/scene-fields-v2/objects.json'
    schema_path = core.PROJECT/'evidence/unity-discovery-v2/game-fields.json'
    manifest_path = core.PROJECT/'evidence/unity-discovery-v2/source-files.json'
    bindings = core.read_json(bindings_path)
    inventory = {r['id']:r for r in core.read_json(inventory_path)['rows']}
    objects = {r['id']:r for r in core.read_json(objects_path)}
    manifest = core.read_json(manifest_path)
    decoder = Decoder(core.read_json(schema_path))
    original_font_asset = (ROOT/'sharedassets0.assets').read_bytes()
    core.require(core.sha(original_font_asset)==manifest['sharedassets0.assets']['sha256'], 'Original font changed')
    asset = next(o.assets_file for o in UnityPy.load(original_font_asset).objects)
    before_font_objects = {pid:o.get_raw_data() for pid,o in asset.objects.items()}
    tree = asset.objects[358].read_typetree()
    vendor = core.PROJECT/'resources/fonts/vendor/noto-complex'
    donor_path = vendor/'NotoSansHebrewLatin-Regular.ttf'
    donor = donor_path.read_bytes()
    core.require(core.sha(donor)==core.read_json(vendor/'provenance.json')['outputs'][donor_path.name]['sha256'], 'Donor changed')
    blocks, budgets, sizes, limits, body_tables, inline, preserved, controls = [], {}, {}, {}, {}, {}, [], []
    missing = {r['origin'] for r in bindings['originalMissingSourceReferences']}
    for row in bindings['dialogueBlocks']:
        node, ids = row['id'], row['sourceIdsInOrder']
        if not ids:
            controls.append(node); continue
        if None in ids:
            core.require(node in missing and all(k is None for k in ids), 'Changed missing-source node')
            preserved.append(node); continue
        core.require(set(ids)<=set(scope['included'])|set(scope['protectedRows']), 'Excluded body text')
        if not set(ids)&set(scope['included']):
            preserved.append(node); continue
        native = inventory[row['renderer']]
        core.require(native['font']=='sharedassets0.assets:358' and native['fontData']['fontSize']==36
                     and native['serializedLocalSize']=={'x':960.0,'y':120.0}, 'Changed native body contract')
        records = [{'id':k,'text':corpus['translations'][k]['text'] if k in scope['included'] else source['records'][k]['text']} for k in ids]
        table = source['records'][ids[0]]['path']
        core.require(all(source['records'][k]['path']==table for k in ids), 'Mixed body tables')
        indices = [source['records'][k]['line']-1 for k in ids]
        blocks.append({'nodeId':node,'indices':indices,'expectedSourceRows':[r['text'] for r in records], 'records':records})
        budgets[node] = [LayoutBudget(960,120,60,n) for n in (36,34,32,30,28,26,24)]
        sizes[node], limits[node], body_tables[node] = 36, 2, table
    for key, row in scope['included'].items():
        roles = {r['role'] for r in row['runtimeBindings']}
        core.require(len(roles)==1, 'Mixed row ownership requires separate routing: '+key)
        role = next(iter(roles))
        if role == 'dialogue-body': continue
        core.require(role in ('speaker-header','choice-label'), 'Unexpected inline role')
        size = 40 if role=='speaker-header' else 30
        for consumer in row['runtimeBindings']:
            native = inventory[consumer['renderer']]
            core.require(native['font']=='sharedassets0.assets:358' and native['fontData']['fontSize']==size,
                         'Changed inline native contract')
        node = 'inline:'+key
        text = corpus['translations'][key]['text']
        blocks.append({'nodeId':node,'records':[{'id':key,'text':text}]})
        # Explicit provisional screen-space cap, not the overflowing serialized rectangle.
        budgets[node] = [LayoutBudget(960,120,80,size)]
        sizes[node], limits[node], inline[node] = size, 1, key
    print('Compiling',len(blocks),'consumers',flush=True)
    prepared, encoded, font, compilation = compile_blocks(blocks,bytes(tree['m_FontData']),donor,'he',budgets,
                                                        native_sizes=sizes,line_limits=limits)
    groups = defaultdict(list)
    for block in prepared:
        node = block['nodeId']
        if node in body_tables: groups[body_tables[node]].append(block)
        else:
            key = inline[node]; record = source['records'][key]
            core.require(len(encoded[node])==1 and block['lines'][0]['logical']==corpus['translations'][key]['text'], 'Inline text loss')
            rows = core.split_table(tables[record['path']])
            rows[record['line']-1] = (encoded[node][0],record['ending'])
            tables[record['path']] = core.join_table(rows)
    plans, remaps = {}, defaultdict(lambda:defaultdict(list))
    for table, table_blocks in groups.items():
        tables[table], plans[table] = append_display_rows(tables[table],core.sha(tables[table]),table_blocks,
            encoded_lines={b['nodeId']:encoded[b['nodeId']] for b in table_blocks},font_sha256=core.sha(font))
        for remap in plans[table]['remaps']:
            scene, pid, index = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]',remap['nodeId']).groups()
            remaps[scene][int(pid)].append({**remap,'nodeIndex':int(index),'table':table})
    payloads, scenes = dict(tables), {}
    for scene, mutations in remaps.items():
        original = (ROOT/scene).read_bytes()
        core.require(core.sha(original)==manifest[scene]['sha256'], 'Original scene changed')
        native = next(o.assets_file for o in UnityPy.load(original).objects)
        before = {pid:o.get_raw_data() for pid,o in native.objects.items()}
        expected = {}
        for pid, changes in mutations.items():
            table = changes[0]['table']; plan = plans[table]
            core.require(all(c['table']==table for c in changes), 'Mixed component tables')
            expected[pid] = patch_speech(before[pid],objects[f'{scene}:{pid}']['sha256'],decoder,changes,
                                         plan['originalRows'],plan['originalRows']+plan['appendedRows'])
            native.objects[pid].set_raw_data(expected[pid])
        payloads[scene] = native.save()
        reread = next(o.assets_file for o in UnityPy.load(payloads[scene]).objects)
        core.require(set(reread.objects)==set(before), 'Scene inventory changed')
        core.require(all(o.get_raw_data()==expected.get(pid,before[pid]) for pid,o in reread.objects.items()), 'Unexpected scene mutation')
        scenes[scene] = {'changedObjects':sorted(expected),'verifiedObjects':len(before)}
    metrics = compilation['fontMetrics']; scale = tree['m_FontSize']/TTFont(BytesIO(font))['head'].unitsPerEm
    tree.update(m_FontData=list(font),m_Name='VN Compiled he',m_FontNames=['VN Compiled he'],
                m_Ascent=metrics['ascent']*scale,m_Descent=metrics['descent']*scale,
                m_LineSpacing=(metrics['ascent']-metrics['descent']+metrics['lineGap'])*scale)
    asset.objects[358].save_typetree(tree)
    payloads['sharedassets0.assets'] = asset.save()
    reread = next(o.assets_file for o in UnityPy.load(payloads['sharedassets0.assets']).objects)
    core.require(set(reread.objects)==set(before_font_objects), 'Font object inventory changed')
    core.require(all(o.get_raw_data()==before_font_objects[pid] for pid,o in reread.objects.items() if pid!=358), 'Unrelated font object changed')
    core.require(reread.objects[358].read_typetree()==tree, 'Font tree readback differs')
    for key, record in source['records'].items():
        if key not in scope['included']:
            plan = plans.get(record['path'], {})
            ending = record['ending']
            if plan.get('finalSourceRowTerminatorAdded') and record['line']==plan['originalRows']:
                core.require(not ending, 'Unexpected existing final row delimiter: '+key)
                ending = '\r\n'  # Appended rows require a separator after the preserved original bytes.
            core.require(core.split_table(tables[record['path']])[record['line']-1]==(record['text'],ending),
                         'Excluded/protected row changed: '+key)
    dependencies = [corpus_path,glossary_path,pack_path/'pack.json',bindings_path,inventory_path,objects_path,schema_path,manifest_path,
                    donor_path,vendor/'provenance.json',core.SOURCE,core.PROJECT/'resources/dialogue-scope.json',Path(__file__).resolve()]
    dependencies += [core.PROJECT/'helltaker_localization'/p for p in ('display_compiler.py','display_baking.py','display_layout.py','display_shaping.py','dialogue_rows.py','dialogue_scene.py','core.py')]
    report = {'locale':'he','sourceFingerprint':source['fingerprint'],'packFingerprint':pack['fingerprint'],
              'status':'full scoped native candidate; independent review and native acceptance pending',
              'inputs':{str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in dependencies},
              'compilation':compilation,'tables':plans,'inlineRows':inline,'scenes':scenes,
              'preservedNodes':preserved,'controlOnlyNodes':controls,
              'counts':{'dialogueRecords':len(scope['included']),'bodyNodes':len(body_tables),'inlineRows':len(inline),'tables':len(tables),'scenes':len(scenes)},
              'files':{p:{'sha256':core.sha(blob),'sourceSha256':source['files'][p]['sha256'] if p in source['files'] else manifest[p]['sha256']} for p,blob in payloads.items()},
              'limits':['Header/choice 960-unit cap is provisional; visible budgets and synthetic bold require native review.',
                        'Appending display rows adds a terminator after an unterminated final source row; original values and bytes remain preserved.',
                        'No installation, runtime progression, independent semantic review or release acceptance claimed.']}
    output.mkdir(parents=True)
    for path, blob in payloads.items(): core.atomic_write(output/'files'/path,blob)
    core.atomic_write(output/'font.ttf',font)
    core.atomic_write(output/'candidate.json',core.json_bytes(report))
    return report['counts']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus',type=Path,required=True)
    parser.add_argument('--pack',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    print(build(args.corpus,args.pack,args.output))
