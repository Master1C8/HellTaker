#!/usr/bin/env python3
"""Read-only ritual stage/collider graph; does not prove runtime reachability."""
import argparse
import hashlib
import json
from pathlib import Path
import UnityPy


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists() or args.data_root.resolve() in args.output.resolve().parents:
        raise ValueError('Use a new evidence path outside game data')
    manifest = Path('evidence/unity-discovery-v2/source-files.json')
    source = args.data_root / 'level16'
    assert sha(source) == json.loads(manifest.read_text())['level16']['sha256']
    decoded = Path('evidence/scene-fields-v2/objects.json')
    rows = [r for r in json.loads(decoded.read_text()) if r['class'] == 'ritualScript']
    assert all(r['id'].startswith('level16:') for r in rows)
    env = UnityPy.load(str(source))
    objects = {o.path_id: o for o in env.objects}
    def tree(pid):
        return objects[pid].read_typetree()
    def components(go):
        return [p['component']['m_PathID'] for p in tree(go)['m_Component']]
    def transform(go):
        return next(p for p in components(go) if objects[p].type.name == 'Transform')
    def world(tid, point, seen=()):
        assert tid not in seen
        t = tree(tid); q = t['m_LocalRotation']; s = t['m_LocalScale']; p = t['m_LocalPosition']
        assert abs(q['x']) < 1e-6 and abs(q['y']) < 1e-6
        assert abs(q['z']**2 + q['w']**2 - 1) < 1e-5
        x, y = point[0]*s['x'], point[1]*s['y']
        c, sn = 1-2*q['z']**2, 2*q['z']*q['w']
        result = [c*x-sn*y+p['x'], sn*x+c*y+p['y']]
        father = t['m_Father']; assert father['m_FileID'] == 0
        return world(father['m_PathID'], result, seen+(tid,)) if father['m_PathID'] else result
    edges = []
    for r in rows:
        pid = int(r['id'].split(':')[1]); obj = objects[pid]
        assert hashlib.sha256(obj.get_raw_data()).hexdigest() == r['sha256']
        # Native typetree covers the header only. Custom fields are taken from
        # the separately fully consumed decoder, bound to this exact raw hash.
        header = obj.read_typetree(check_read=False)
        go = header['m_GameObject']['m_PathID']; tid = transform(go)
        colliders = []
        for cid in components(go):
            if objects[cid].type.name != 'BoxCollider2D': continue
            t = tree(cid); off = t['m_Offset']
            colliders.append({'id': cid, 'enabled': t['m_Enabled'], 'isTrigger': t['m_IsTrigger'],
                              'offset': off, 'size': t['m_Size'], 'worldCenter': world(tid,[off['x'],off['y']])})
        refs = r['fields']; assert refs['next']['fileId'] == refs['parent']['fileId'] == 0
        parent, target = refs['parent']['pathId'], refs['next']['pathId']
        edges.append({'component':r['id'],'rawSha256':r['sha256'],'gameObject':go,'name':tree(go)['m_Name'],
                      'enabled':header['m_Enabled'],'selfActive':tree(go)['m_IsActive'],
                      'parent':parent,'next':target,'parentName':tree(parent)['m_Name'] if parent else None,
                      'nextName':tree(target)['m_Name'] if target else None,'colliders':colliders})
    forward = [e for e in edges if e['name']=='winCollider' and e['next']]
    chain=[]; current=197; visited=set()
    while current != 12:
        assert current not in visited; visited.add(current)
        candidates=[e for e in forward if e['parent']==current]; assert len(candidates)==1
        e=candidates[0];chain.append(e);current=e['next']
    il = Path('evidence/scene-fields-v2/all-game-qualified-v1.il.txt')
    method = il.read_text().split('METHOD ritualScript::OnTriggerEnter2D\n', 1)[1].split('\nMETHOD ', 1)[0]
    assert method.count('GameObject::SetActive') == 2 and 'ldstr \"player\"' in method
    report={'schemaVersion':1, 'consumerIlSha256':sha(il), 'consumerMethod':method,'boundary':'Static serialized references, initial flags and transformed collider centers. No runtime puzzle completion or clue decoding claimed.',
            'sourceSha256':sha(source),'decodedObjectsSha256':sha(decoded),'recipeSha256':sha(Path(__file__)),
            'UnityPy':UnityPy.__version__,'edges':edges,'forwardChain':chain,
            'entry':{'id':197,'initiallyActive':tree(197)['m_IsActive']},
            'terminal':{'id':12,'name':tree(12)['m_Name'],'initiallyActive':tree(12)['m_IsActive']},
            'remaining':['Map encoded clue sprites to these collider transitions.','Verify runtime activation and successful portal entry without altering saved progress.'],
            'preservation':'Keep encoded clue pixels, stage references, player tag and collider geometry unchanged in every locale.','gameWrites':False}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'edges':len(edges),'forwardSteps':len(chain),'chain':[197]+[e['next'] for e in chain]}))


if __name__ == '__main__':
    main()
