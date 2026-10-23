"""Compose a complete supported Latin native candidate while preserving the original font."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import UnityPy
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows
from helltaker_localization.dialogue_scene import patch_speech
from tools.extract_scene_fields import Decoder
from tools.plan_original_font_dialogue import ROOT, SUPPORTED_LOCALES


def build(layout_path, pack_path, output):
    layout_path,pack_path,output=map(Path.resolve,(layout_path,pack_path,output))
    core.require(not output.exists() and core.PROJECT/'build' in output.parents,'Choose a new build output')
    layout=core.read_json(layout_path)
    locale=layout['locale']
    core.require(locale in SUPPORTED_LOCALES and not layout['overflow'],'Expected supported complete layout without overflow')
    for name,digest in layout['inputs'].items():
        core.require(core.sha(core.checked_path(core.PROJECT,name).read_bytes())==digest,'Layout input changed: '+name)
    source=core.validate_source(core.read_json(core.SOURCE));scope=core.read_json(core.PROJECT/'resources/dialogue-scope.json')
    core.require(layout['sourceFingerprint']==source['fingerprint'],'Stale layout source')
    pack=core.verify_pack(pack_path)
    core.require(pack['locale']==locale and pack['sourceFingerprint']==source['fingerprint'],'Wrong table pack')
    corpora=[core.checked_path(core.PROJECT,p) for p in layout['inputs'] if Path(p).name=='dialogue-translation.json']
    core.require(len(corpora)==1,'Expected one bound corpus')
    corpus=core.read_json(corpora[0]);glossary_path=core.PROJECT/f'data/games/helltaker/locales/{locale}.json'
    core.require(core.sha(glossary_path.read_bytes())==corpus['glossarySha256'],'Stale glossary')
    for key,row in source['records'].items():
        expected=corpus['translations'][key]['text'] if key in corpus['translations'] else row['text']
        core.require(core.split_table((pack_path/'files'/row['path']).read_bytes())[row['line']-1]==(expected,row['ending']),
                     'Pack/corpus mismatch: '+key)
    manifest_path=core.PROJECT/'evidence/unity-discovery-v2/source-files.json';manifest=core.read_json(manifest_path)
    core.require(core.sha((ROOT/'sharedassets0.assets').read_bytes())==layout['originalFontAssetSha256']==manifest['sharedassets0.assets']['sha256'],
                 'Original font baseline changed')
    objects_path=core.PROJECT/'evidence/scene-fields-v2/objects.json';objects={r['id']:r for r in core.read_json(objects_path)}
    schema_path=core.PROJECT/'evidence/unity-discovery-v2/game-fields.json';decoder=Decoder(core.read_json(schema_path))
    groups=defaultdict(list)
    for node,row in layout['layouts'].items():
        match=re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]',node)
        core.require(match is not None,'Unknown body identity')
        scene,pid,index=match.groups();obj=objects[f'{scene}:{pid}']
        table=obj['fields']['txtDir'].replace('\\','/').lstrip('/')
        indices=obj['fields']['dialogueArray'][int(index)]['talkText']
        core.require([f'{table}:L{i+1:04d}' for i in indices]==[r['id'] for r in row['records']],'Body source mapping differs')
        size=row['budget']['font_size_px'];core.require(size in (36,34,32,30,28),'Unsupported native size')
        groups[table].append({'nodeId':node,'indices':indices,'expectedSourceRows':[r['text'] for r in row['records']],
                              'records':row['records'],'lines':row['lines'],'displayFontSize':size if size!=36 else None})
    payloads,plans,remaps={},{},defaultdict(lambda:defaultdict(list))
    for table in source['files']:
        raw=(pack_path/'files'/table).read_bytes()
        if table not in groups:
            payloads[table]=raw;continue
        payloads[table],plans[table]=append_display_rows(raw,core.sha(raw),groups[table])
        for change in plans[table]['remaps']:
            scene,pid,index=re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]',change['nodeId']).groups()
            remaps[scene][int(pid)].append({**change,'nodeIndex':int(index),'table':table})
    scenes={}
    for scene,changes in remaps.items():
        original=(ROOT/scene).read_bytes();core.require(core.sha(original)==manifest[scene]['sha256'],'Original scene changed: '+scene)
        native=next(o.assets_file for o in UnityPy.load(original).objects)
        before={pid:o.get_raw_data() for pid,o in native.objects.items()};expected={}
        for pid,mutations in changes.items():
            table=mutations[0]['table'];plan=plans[table]
            core.require(all(m['table']==table for m in mutations),'Mixed component tables')
            expected[pid]=patch_speech(before[pid],objects[f'{scene}:{pid}']['sha256'],decoder,mutations,
                                       plan['originalRows'],plan['originalRows']+plan['appendedRows'])
            native.objects[pid].set_raw_data(expected[pid])
        payloads[scene]=native.save();reread=next(o.assets_file for o in UnityPy.load(payloads[scene]).objects)
        core.require(set(reread.objects)==set(before),'Native object inventory changed')
        core.require(all(o.get_raw_data()==expected.get(pid,before[pid]) for pid,o in reread.objects.items()),'Unexpected native object mutation')
        scenes[scene]={'changedObjects':sorted(expected),'verifiedObjects':len(before)}
    for key,row in source['records'].items():
        if key in scope['included']:continue
        ending=row['ending'];plan=plans.get(row['path'],{})
        if plan.get('finalSourceRowTerminatorAdded') and row['line']==plan['originalRows']:
            core.require(not ending,'Unexpected final row delimiter');ending='\r\n'
        core.require(core.split_table(payloads[row['path']])[row['line']-1]==(row['text'],ending),'Excluded/protected row changed: '+key)
    paths=[layout_path,pack_path/'pack.json',objects_path,schema_path,manifest_path,glossary_path,Path(__file__).resolve(),
           core.PROJECT/'helltaker_localization/dialogue_rows.py',core.PROJECT/'helltaker_localization/dialogue_scene.py']
    report={'locale':locale,'adapter':'original-font-latin-v1','status':'complete native candidate; independent review and native acceptance pending',
            'sourceFingerprint':source['fingerprint'],'layoutPlan':str(layout_path.relative_to(core.PROJECT)),
            'tablePack':str(pack_path.relative_to(core.PROJECT)),'inputs':{str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in paths},
            'font':{'object':358,'assetSha256':layout['originalFontAssetSha256'],'changed':False},
            'tables':plans,'scenes':scenes,'counts':{'dialogueRecords':len(scope['included']),'tables':len(source['files']),
               'scenes':len(scenes),'remappedBodyNodes':len(layout['layouts']),'preservedNodes':len(layout['preservedNodes'])},
            'files':{p:{'sha256':core.sha(raw),'sourceSha256':source['files'][p]['sha256'] if p in source['files'] else manifest[p]['sha256']} for p,raw in payloads.items()},
            'limits':['Original font, headers and choices retained as logical Unicode; native layout/bold/progression unverified.',
                      'Appended rows require a separator after any unterminated final source row; source values and original byte prefix preserved.',
                      'No game installation, independent review or release acceptance claimed.']}
    output.mkdir(parents=True)
    for p,raw in payloads.items():core.atomic_write(output/'files'/p,raw)
    core.atomic_write(output/'candidate.json',core.json_bytes(report));return report['counts']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--layout',required=True,type=Path);parser.add_argument('--pack',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    print(build(args.layout,args.pack,args.output))
