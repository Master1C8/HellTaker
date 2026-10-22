#!/usr/bin/env python3
"""Read native activation surfaces for retained original scene anomalies."""
import argparse
import collections
import json
import struct
from pathlib import Path
import UnityPy
from inventory_unity_assets import sha
from inspect_scene_entrypoints import references


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.data_root.resolve() in args.output.resolve().parents:
        raise ValueError('Choose a new output outside game data')
    manifest = json.loads(Path('evidence/unity-discovery-v2/source-files.json').read_text())
    for name, row in manifest.items():
        assert sha((args.data_root / name).read_bytes()) == row['sha256']
    env = UnityPy.load(str(args.data_root))
    objects = {f'{Path(o.assets_file.name).name}:{o.path_id}': o for o in env.objects}
    decoded = json.loads(Path('evidence/scene-fields-v2/objects.json').read_text())
    classes = {r['id']: r['class'] for r in decoded}
    def resolve(obj, ref):
        asset = Path(obj.assets_file.name).name
        if ref['m_FileID']:
            asset = Path(obj.assets_file.externals[ref['m_FileID']-1].path.replace('\\','/')).name
        return f'{asset}:{ref["m_PathID"]}'
    targets = []
    for key in ['level27:2886', 'level8:1020', 'level21:909', 'level26:1699', 'level9:761']:
        obj = objects[key];head = obj.parse_monobehaviour_head()
        go = resolve(obj, {'m_FileID': head.m_GameObject.m_FileID, 'm_PathID': head.m_GameObject.m_PathID})
        current = go;chain=[]
        while current:
            g = objects[current];tree=g.read_typetree()
            components = [resolve(g,c['component']) for c in tree['m_Component']]
            chain.append({'id':current, 'name':tree['m_Name'], 'activeSelf':tree['m_IsActive'],
                          'components':[{'id':x,'class':classes.get(x,objects[x].type.name)} for x in components]})
            transforms = [objects[x] for x in components if objects[x].type.name in ('Transform','RectTransform')]
            assert len(transforms)==1
            father=transforms[0].read_typetree()['m_Father']
            current = resolve(objects[resolve(transforms[0],father)],objects[resolve(transforms[0],father)].read_typetree()['m_GameObject']) if father['m_PathID'] else None
        selected={key,*[x['id'] for x in chain]};incoming=[]
        for row in decoded:
            source=objects[row['id']]
            for field,ref in references(row['fields']):
                if not ref['pathId']:continue
                target=resolve(source,{'m_FileID':ref['fileId'],'m_PathID':ref['pathId']})
                if target in selected:incoming.append({'id':row['id'],'class':row['class'],'field':field,'target':target})
        targets.append({'component':key,'componentSha256':sha(obj.get_raw_data()),'hierarchy':chain,'incomingCustomReferences':incoming})
    clips=[];binding_types=collections.Counter();ui_events=[]
    for key,obj in sorted(objects.items()):
        if obj.type.name=='AnimationClip':
            tree=obj.read_typetree();bindings=tree['m_ClipBindingConstant']['genericBindings']
            binding_types.update(str(b['typeID']) for b in bindings)
            clips.append({'id':key,'sha256':sha(obj.get_raw_data()),'name':tree['m_Name'],
                          'gameObjectBindings':[b for b in bindings if b['typeID']==1],
                          'floatCurves':[{'attribute':c.get('attribute'),'path':c.get('path'),'classID':c.get('classID')} for c in tree['m_FloatCurves']],
                          'eventFunctions':[e['functionName'] for e in tree['m_Events']]})
        if obj.type.name=='MonoBehaviour':
            script=obj.parse_monobehaviour_head().m_Script.deref().read()
            name=script.m_Namespace+'.'+script.m_ClassName
            if name in ('UnityEngine.UI.Text','UnityEngine.UI.Image'):
                raw=obj.get_raw_data();size=struct.unpack_from('<i',raw,28)[0];offset=(32+size+3)&~3
                assert 0<=size<=len(raw)-32
                count=struct.unpack_from('<i',raw,offset+32)[0]
                ui_events.append({'id':key,'class':name,'persistentCullEventCount':count})
    report={'schemaVersion':1,'sourceManifestSha256':sha(Path('evidence/unity-discovery-v2/source-files.json').read_bytes()),
            'recipeSha256':sha(Path(__file__).read_bytes()),'targets':targets,'animationClips':clips,
            'genericBindingTypes':dict(binding_types),'graphicCullEvents':ui_events,
            'counts':{'clips':len(clips),'gameObjectAnimationBindings':sum(len(c['gameObjectBindings']) for c in clips),
                      'graphicComponents':len(ui_events),'nonemptyGraphicEvents':sum(r['persistentCullEventCount']!=0 for r in ui_events)},
            'limits':'Static animation binding, Graphic UnityEvent and custom PPtr inventory only. Other framework behavior and runtime collision reachability are not inferred.',
            'gameWrites':False}
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['counts']))


if __name__=='__main__':main()
