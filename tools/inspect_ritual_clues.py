#!/usr/bin/env python3
"""Bind reviewed ritual clue symbols to native sprites and static movement steps."""
import argparse
import hashlib
import json
from pathlib import Path
import UnityPy


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    if a.output.exists() or a.data_root.resolve() in a.output.resolve().parents:
        raise ValueError('Choose a new evidence path outside game data')
    manifest_path=Path('evidence/unity-discovery-v2/source-files.json')
    manifest=json.loads(manifest_path.read_text()); cache={}; checked={}
    def load(asset):
        if asset not in cache:
            p=a.data_root/asset
            assert digest(p)==manifest[asset]['sha256']
            checked[asset]=digest(p)
            e=UnityPy.load(str(p));cache[asset]={o.path_id:o for o in e.objects}
        return cache[asset]
    def resolve(asset,ref):
        fid=ref.get('fileId',ref.get('m_FileID'))
        pid=ref.get('pathId',ref.get('m_PathID'))
        assert pid
        if fid:
            f=next(iter(load(asset).values())).assets_file
            asset=Path(f.externals[fid-1].path.replace('\\','/')).name
        return asset,load(asset)[pid]
    def sprite(asset,ref):
        asset,obj=resolve(asset,ref);assert obj.type.name=='Sprite'
        t=obj.read_typetree();ta,tex=resolve(asset,t['m_RD']['texture'])
        return {'sprite':f'{asset}:{obj.path_id}','name':t['m_Name'],
                'texture':f'{ta}:{tex.path_id}','spriteRawSha256':hashlib.sha256(obj.get_raw_data()).hexdigest()}
    decoded=Path('evidence/scene-fields-v2/objects.json');rows=json.loads(decoded.read_text())
    def verified(r):
        asset,pid=r['id'].split(':')
        assert hashlib.sha256(load(asset)[int(pid)].get_raw_data()).hexdigest()==r['sha256']
        return asset,r['fields']
    clues=[]
    for r in rows:
        if not r['fields'].get('ritualNumber'):continue
        asset,f=verified(r)
        clues.append({'component':r['id'],'rawSha256':r['sha256'],'saveKey':f['ritualNumber'],
                      'epilogueNumber':f['epilogueNumber'],'outcome':f['dialogueArray'][0]['outcome'],
                      'display':sprite(asset,f['dialogueArray'][0]['newSprite'])})
    menu=next(r for r in rows if r['id']=='level16:1613');asset,f=verified(menu)
    displays={k:sprite(asset,f[k]) for k in ['doneCode01','doneCode02','doneCode03','emptyCode']}
    all_menus=[]
    for row in rows:
        if row['class']!='pauseMenu':continue
        ma,mf=verified(row)
        mapped={k:sprite(ma,mf[k]) for k in displays}
        assert all(mapped[k]['texture']==displays[k]['texture'] for k in displays)
        all_menus.append({'component':row['id'],'rawSha256':row['sha256'],'DLC':mf['DLC'],'sprites':mapped})
    graph_path=Path('evidence/ritual-contract-02.json');graph=json.loads(graph_path.read_text())
    centers=[e['colliders'][0]['worldCenter'] for e in graph['forwardChain']]
    directions=[]
    lookup={(0,-1):'down',(0,1):'up',(1,0):'right',(-1,0):'left'}
    for p,q in zip(centers,centers[1:]):
        delta=[q[i]-p[i] for i in range(2)]; rounded=tuple(round(x) for x in delta)
        assert max(abs(delta[i]-rounded[i]) for i in range(2))<1e-5
        directions.append(lookup[rounded])
    # Human-read orientations from native-resolution images, not OCR or names.
    visual=[['down','up','right','up'],['left','down','down','left'],['up','down','right','up']]
    assert directions==sum(visual,[])
    expected=[('Alfa','sharedassets4.assets:13','sharedassets0.assets:127'),
              ('Beta','sharedassets5.assets:16','sharedassets0.assets:79'),
              ('Gamma','sharedassets6.assets:10','sharedassets0.assets:147')]
    for i,(key,tablet,strip) in enumerate(expected):
        clue=next(c for c in clues if c['saveKey']==key)
        assert clue['display']['texture']==tablet
        assert displays[f'doneCode0{i+1}']['texture']==strip
        clue['reviewedSymbolDirections']=visual[i]
    assert displays['emptyCode']['texture']=='sharedassets0.assets:107'
    result={'schemaVersion':1,'game':'helltaker','steamBuildId':'6791993',
            'recipeSha256':digest(Path(__file__)),'sourceFiles':checked,
            'decodedObjectsSha256':digest(decoded),'graphSha256':digest(graph_path),
            'clues':clues,'pauseMenu':{'component':menu['id'],'rawSha256':menu['sha256'],'sprites':displays},
            'allPauseMenus':all_menus,'staticMovementDirections':directions,'symbolCorrespondence':'passed for three native tablet images and three menu strips; exact match to 12 successive collider-center deltas after entry',
            'preserveExactly':['Alfa','Beta','Gamma','player'],
            'adaptation':'Keep all seven ritual textures and technical identifiers unchanged in every locale. Symbols encode directions, not ordinary text. Empty strip has four diamond placeholders.',
            'positiveScenario':'With the three clues collected, the three menu strips must match the tablets; entering the 12 directions after the entry tile must reveal the portal.',
            'negativeScenario':'A wrong move must return to the initial stage. Uncollected clues must keep placeholder strips; localization must not reveal them early.',
            'limits':['Runtime scenarios not executed.','All 30 decoded pauseMenu sprite bindings agree; runtime activation is not inferred from bindings.','Save-key consumer semantics inspected in IL separately; no preferences were written.'],
            'gameWrites':False}
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'clues':len(clues),'directions':directions,'verifiedFiles':len(checked)}))


if __name__=='__main__':main()
