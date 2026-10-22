#!/usr/bin/env python3
"""Read-only sprite/rendering dependency inventory for the known embedded groups."""
import argparse
import hashlib
import json
from pathlib import Path
import UnityPy


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def refs(value,path=''):
    if isinstance(value,dict):
        if set(value)=={'m_FileID','m_PathID'}: yield path,value
        else:
            for key,child in value.items():yield from refs(child,path+'.'+key)
    elif isinstance(value,list):
        for i,child in enumerate(value):yield from refs(child,path+f'[{i}]')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists() or args.data_root.resolve() in args.output.resolve().parents:
        raise ValueError('Choose a new evidence path outside game data')
    source=Path('resources/embedded-text-findings.json');groups=json.loads(source.read_text())['groups']
    targets={o['id']:g['id'] for g in groups for o in g['sourceOccurrences']}
    manifest_path=Path('evidence/unity-discovery-v2/source-files.json');manifest=json.loads(manifest_path.read_text())
    for rel,r in manifest.items():assert sha(args.data_root/rel)==r['sha256']
    env=UnityPy.load(str(args.data_root));objects={f'{Path(o.assets_file.name).name}:{o.path_id}':o for o in env.objects}
    def resolve(obj,ref):
        asset=Path(obj.assets_file.name).name
        if ref['m_FileID']:
            asset=Path(obj.assets_file.externals[ref['m_FileID']-1].path.replace('\\','/')).name
        return f'{asset}:{ref["m_PathID"]}'
    sprites={}
    for key,obj in objects.items():
        if obj.type.name!='Sprite':continue
        t=obj.read_typetree();texture=resolve(obj,t['m_RD']['texture'])
        if texture in targets:
            sprites[key]={'id':key,'name':t['m_Name'],'texture':texture,'group':targets[texture],
                          'rawSha256':hashlib.sha256(obj.get_raw_data()).hexdigest()}
    renderers=[];clips=[];native_counts={}
    for key,obj in objects.items():
        kind=obj.type.name
        if kind not in ('SpriteRenderer','AnimationClip'):continue
        native_counts[kind]=native_counts.get(kind,0)+1
        t=obj.read_typetree()
        if kind=='SpriteRenderer':
            target=resolve(obj,t['m_Sprite'])
            if target not in sprites:continue
            goid=resolve(obj,t['m_GameObject']);go=objects[goid].read_typetree()
            renderers.append({'id':key,'sprite':target,'gameObject':goid,'gameObjectName':go['m_Name'],
                              'activeSelf':go['m_IsActive'],'enabled':t['m_Enabled'],
                              'rawSha256':hashlib.sha256(obj.get_raw_data()).hexdigest()})
        else:
            matches=[]
            for field,ref in refs(t):
                if not ref['m_PathID']:continue
                target=resolve(obj,ref)
                if target in sprites:matches.append({'field':field,'sprite':target})
            if matches:clips.append({'id':key,'name':t['m_Name'],'references':matches,
                                     'rawSha256':hashlib.sha256(obj.get_raw_data()).hexdigest()})
    decoded_path=Path('evidence/scene-fields-v2/objects.json')
    lab=[]
    for row in json.loads(decoded_path.read_text()):
        if row['class']!='LabScript':continue
        owner=objects[row['id']]
        assert hashlib.sha256(owner.get_raw_data()).hexdigest()==row['sha256']
        bindings=[]
        for ref in row['fields']['cogitators']:
            aid=resolve(owner,{'m_FileID':ref['fileId'],'m_PathID':ref['pathId']})
            animator=objects[aid];at=animator.read_typetree()
            cid=resolve(animator,at['m_Controller']);controller=objects[cid];ct=controller.read_typetree()
            bindings.append({'animator':aid,'gameObject':resolve(animator,at['m_GameObject']),
                             'controller':cid,'controllerName':ct['m_Name'],
                             'controllerRawSha256':hashlib.sha256(controller.get_raw_data()).hexdigest(),
                             'controllerStrings':ct['m_TOS'],
                             'clips':[resolve(controller,x) for x in ct['m_AnimationClips']]})
        if bindings:lab.append({'component':row['id'],'rawSha256':row['sha256'],'bindings':bindings})
    il_path=Path('evidence/scene-fields-v2/all-game-qualified-v2.il.txt')
    method=il_path.read_text().split('METHOD LabScript::PillarBrk\n',1)[1].split('\nMETHOD ',1)[0]
    assert 'ldfld cogitators' in method and 'ldstr "off"' in method and 'Animator::SetTrigger' in method
    r={'schemaVersion':1,'sourceFindingsSha256':sha(source),'sourceManifestSha256':sha(manifest_path),
       'labControllers':lab,'decodedObjectsSha256':sha(decoded_path),'consumerIlSha256':sha(il_path),'labConsumerMethod':method,
       'recipeSha256':sha(Path(__file__)),'UnityPy':UnityPy.__version__,
       'verifiedSourceFiles':len(manifest),'scannedNativeTypes':native_counts,
       'targetTextures':len(targets),'sprites':list(sprites.values()),'spriteRenderers':renderers,'animationClips':clips,
       'unmatchedTextures':sorted(set(targets)-{s['texture'] for s in sprites.values()}),
       'boundary':'All native Sprite-to-texture, SpriteRenderer-to-sprite and AnimationClip PPtr references. UI.Image and custom component sprite consumers are not covered by this report. No dynamic activation or timeline order inferred.',
       'gameWrites':False}
    args.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'textures':len(targets),'sprites':len(sprites),'renderers':len(renderers),'clips':len(clips),'unmatched':r['unmatchedTextures'],'scanned':native_counts}))


if __name__=='__main__':main()
