#!/usr/bin/env python3
"""Map every discovered text renderer to serialized consumers and initial hierarchy."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import UnityPy
from inventory_unity_assets import ui_text


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def refs(value, path=''):
    if isinstance(value, dict):
        if set(value)=={'fileId','pathId'}: yield path,value
        else:
            for key,child in value.items(): yield from refs(child,path+'.'+key)
    elif isinstance(value,list):
        for i,child in enumerate(value): yield from refs(child,path+f'[{i}]')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    if a.output.exists() or a.data_root.resolve() in a.output.resolve().parents:
        raise ValueError('Use a new evidence path outside game data')
    initial=Path('evidence/unity-discovery-v2/initial-text.json')
    decoded=Path('evidence/scene-fields-v2/objects.json')
    manifest=json.loads(Path('evidence/unity-discovery-v2/source-files.json').read_text())
    texts=json.loads(initial.read_text());custom=json.loads(decoded.read_text())
    cache={};checked={}
    def load(asset):
        if asset not in cache:
            p=a.data_root/asset;assert digest(p)==manifest[asset]['sha256'];checked[asset]=digest(p)
            env=UnityPy.load(str(p));cache[asset]={o.path_id:o for o in env.objects}
        return cache[asset]
    def resolve(asset,ref):
        if ref['fileId']:
            f=next(iter(load(asset).values())).assets_file
            asset=Path(f.externals[ref['fileId']-1].path.replace('\\','/')).name
        return f'{asset}:{ref["pathId"]}'
    consumers=collections.defaultdict(list)
    indirect=collections.defaultdict(list)
    for r in custom:
        asset,pid=r['id'].split(':');obj=load(asset)[int(pid)]
        assert hashlib.sha256(obj.get_raw_data()).hexdigest()==r['sha256']
        for field,ref in refs(r['fields']):
            if ref['pathId']:
                consumers[resolve(asset,ref)].append({'component':r['id'],'class':r['class'],'field':field})
        if r['class']=='pauseMenu':
            indirect[resolve(asset,r['fields']['menu'])].append({'component':r['id'],'class':'pauseMenu','field':'.menu.GetComponent<Text>()','method':'pauseMenu::Start','source':'local/m.json:L0005'})
    result=[]
    for r in texts:
        asset=r['asset'];obj=load(asset)[r['pathId']]
        if r['renderer']=='UnityEngine.UI.Text':
            assert ui_text(obj.get_raw_data())['text']==r['text']
            head=obj.parse_monobehaviour_head();assert head.m_GameObject.m_FileID==0
            go=head.m_GameObject.m_PathID
        else:
            tree=obj.read_typetree();assert tree['m_Text']==r['text'];assert tree['m_GameObject']['m_FileID']==0
            go=tree['m_GameObject']['m_PathID']
        direct=consumers[f'{asset}:{r["pathId"]}']
        via=indirect[f'{asset}:{go}']
        chain=[];seen=set();current=go
        while current:
            assert current not in seen;seen.add(current)
            g=load(asset)[current].read_typetree()
            chain.append({'gameObject':current,'name':g['m_Name'],'activeSelf':g['m_IsActive']})
            ts=[load(asset)[c['component']['m_PathID']] for c in g['m_Component'] if load(asset)[c['component']['m_PathID']].type.name in ('Transform','RectTransform')]
            assert len(ts)==1
            father=ts[0].read_typetree()['m_Father'];assert father['m_FileID']==0
            current=load(asset)[father['m_PathID']].read_typetree()['m_GameObject']['m_PathID'] if father['m_PathID'] else 0
        roles={c['class']+c['field'] for c in direct}
        if via: category='external-menu-title';reason='pauseMenu::Start uses GetComponent<Text>() on the exact menu GameObject and assigns menuTxt[4].'
        elif any(c['class'] in ('GoalSprite','Credits','widgetScript','pauseMenu','bossHp') for c in direct):
            category='bound-display';reason='Bound to known display consumer; per-method table/numeric mapping and activation checks still apply.'
        elif any(c['class'] in ('Player','widgetScript_ch2','LabScript') for c in direct):
            category='numeric-display';reason='Counter/timer renderer; preserve numeric formatting. Presence of a field alone does not prove it is updated.'
        elif r['text'] in ('I','II','III','IV','V','VI','VII','VIII','IX','X','EX'):
            category='chapter-marker';reason='Serialized chapter-marker value; preserve exact Latin/Roman identifier.'
        elif not r['text']:category='empty';reason='No initial wording.'
        elif r['text'].isdigit():category='numeric-initial';reason='Numeric initial value; preserve exact digits.'
        else:category='unresolved-initial';reason='No direct or verified indirect consumer; initial inactivity is not proof of permanent invisibility.'
        result.append({'id':r['id'],'text':r['text'],'renderer':r['renderer'],
                       'rawSha256':hashlib.sha256(obj.get_raw_data()).hexdigest(),'directConsumers':direct,'indirectConsumers':via,
                       'hierarchy':chain,'initiallyActiveInHierarchy':all(x['activeSelf'] for x in chain),
                       'category':category,'reason':reason})
    il=Path('evidence/scene-fields-v2/all-game-qualified-v2.il.txt')
    assert '0066 callvirt GameObject::GetComponent<UnityEngine.UI.Text>' in il.read_text()
    report={'schemaVersion':1,'sourceFiles':checked,'initialTextSha256':digest(initial),'decodedObjectsSha256':digest(decoded),
            'consumerIlSha256':digest(il),'recipeSha256':digest(Path(__file__)),
            'counts':dict(collections.Counter(x['category'] for x in result)),'renderers':result,
            'boundary':'All 735 initial renderers, all decoded custom PPtr fields and exact pauseMenu menu-object GetComponent<Text> binding. No exhaustive dynamic reachability or runtime text acceptance.',
            'gameWrites':False}
    assert len(result)==735
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['counts']))


if __name__=='__main__':main()
