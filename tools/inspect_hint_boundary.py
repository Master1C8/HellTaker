#!/usr/bin/env python3
"""Bound phase-one hint reachability using original void-wall geometry.

All other obstacles are ignored, giving the player more movement than the game.
This is a static grid/linecast model, not a Unity physics or gameplay test.
"""
import argparse
import collections
import json
import math
from pathlib import Path
import UnityPy
from inventory_unity_assets import sha


def segment_hits(a, b, box):
    low, high = 0.0, 1.0
    for axis in range(2):
        delta = b[axis]-a[axis]
        if abs(delta)<1e-10:
            if not box[axis]<=a[axis]<=box[axis+2]:return False
        else:
            t0=(box[axis]-a[axis])/delta;t1=(box[axis+2]-a[axis])/delta
            low=max(low,min(t0,t1));high=min(high,max(t0,t1))
            if low>high:return False
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():raise ValueError('Use a new output path')
    native=args.data_root/'level21';raw=native.read_bytes()
    assert sha(raw)==json.load(open('evidence/unity-discovery-v2/source-files.json'))['level21']['sha256']
    env=UnityPy.load(raw);objs={o.path_id:o for o in env.objects}
    decoded={int(x['id'].split(':')[1]):x for x in json.load(open('evidence/scene-fields-v2/objects.json')) if x['id'].startswith('level21:')}
    def go_of(pid):return objs[pid].parse_monobehaviour_head().m_GameObject.m_PathID
    def geometry(go, require_unanimated=True):
        x=y=0.;active=True;chain=[]
        while go:
            tree=objs[go].read_typetree();active=active and tree['m_IsActive']
            components=[objs[c['component']['m_PathID']] for c in tree['m_Component']]
            if require_unanimated:
                if any(o.type.name in ('Animator','Animation') for o in components):
                    raise ValueError('Animated hierarchy')
            ts=[o for o in components if o.type.name=='Transform'];assert len(ts)==1
            t=ts[0].read_typetree();q=t['m_LocalRotation'];scale=t['m_LocalScale']
            assert all(abs(q[k])<1e-7 for k in ['x','y','z']) and abs(abs(q['w'])-1)<1e-7
            assert scale['x']==scale['y']==scale['z']==1
            x+=t['m_LocalPosition']['x'];y+=t['m_LocalPosition']['y'];chain.append(go)
            parent=t['m_Father'];assert parent['m_FileID']==0
            go=objs[parent['m_PathID']].read_typetree()['m_GameObject']['m_PathID'] if parent['m_PathID'] else 0
        return (x,y),active,chain
    player=decoded[886];assert player['fields']['blockingLayer']==256
    start,active,_=geometry(go_of(886), require_unanimated=False);assert active
    hint,active,hint_chain=geometry(go_of(909));assert active
    walls=[];excluded=[]
    for pid,row in decoded.items():
        if row['class']!='Asset' or not row['fields'].get('voidSpace'):continue
        assert sha(objs[pid].get_raw_data())==row['sha256']
        go=go_of(pid);g=objs[go].read_typetree()
        try:position,active,chain=geometry(go)
        except ValueError as error:
            if str(error)!='Animated hierarchy':raise
            excluded.append({'component':row['id'],'reason':'Animated hierarchy treated as passable'})
            continue
        if not active or not (256 & (1<<g['m_Layer'])):continue
        components=[objs[c['component']['m_PathID']] for c in g['m_Component']]
        bodies=[o.read_typetree() for o in components if o.type.name=='Rigidbody2D']
        assert len(bodies)==1 and bodies[0]['m_BodyType']==1 and bodies[0]['m_Simulated']
        boxes=[o for o in components if o.type.name=='BoxCollider2D'];assert len(boxes)==1
        box=boxes[0].read_typetree();assert box['m_Enabled'] and not box['m_IsTrigger']
        assert not box['m_UsedByComposite'] and box['m_EdgeRadius']==0
        cx=position[0]+box['m_Offset']['x'];cy=position[1]+box['m_Offset']['y']
        rect=[cx-box['m_Size']['x']/2,cy-box['m_Size']['y']/2,cx+box['m_Size']['x']/2,cy+box['m_Size']['y']/2]
        walls.append({'component':f'level21:{pid}','gameObject':go,'ancestors':chain,'bounds':rect,'colliderSha256':sha(boxes[0].get_raw_data())})
    assert walls
    # Bounds are only a failure detector: escape makes the result inconclusive.
    bound=math.ceil(max(abs(v-start[i%2]) for w in walls for i,v in enumerate(w['bounds'])))+3
    pending=collections.deque([(0,0)]);seen={(0,0)};escaped=False
    while pending:
        cell=pending.popleft();a=(start[0]+cell[0],start[1]+cell[1])
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            nxt=(cell[0]+dx,cell[1]+dy);b=(start[0]+nxt[0],start[1]+nxt[1])
            if any(segment_hits(a,b,w['bounds']) for w in walls):continue
            if max(abs(nxt[0]),abs(nxt[1]))>bound:escaped=True;continue
            if nxt not in seen:seen.add(nxt);pending.append(nxt)
    overlaps=[c for c in seen if abs(start[0]+c[0]-hint[0])<=0.7 and abs(start[1]+c[1]-hint[1])<=0.7]
    report={'schemaVersion':1,'sceneSha256':sha(raw),'recipeSha256':sha(Path(__file__).read_bytes()),
            'start':start,'hint':hint,'hintAncestors':hint_chain,'blockingLayer':256,'voidWalls':walls,'excludedVoidAssets':excluded,
            'reachableGridCells':sorted(seen),'escapedAnalysisBounds':escaped,'possibleHintOverlapCells':overlaps,
            'status':'bounded-static-unreachable' if not escaped and not overlaps else 'inconclusive',
            'model':'Cardinal unit moves with segment-box blocking. Ignore all non-void obstacles. Hint overlap uses conservative 0.7 half-extent (0.45 hint + 0.25 player).',
            'assumptions':['Void walls retain their original active, kinematic collider state.','Movement follows inspected Moving.Move and Player.OnCantMove; voidSpace prevents kicking these walls.','No external teleport/reparent or uninspected framework mutation.'],
            'limits':'Not a runtime physics proof or source handoff. Dynamic external changes remain outside this model.','gameWrites':False}
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'voidWalls':len(walls),'reachableCells':len(seen),'start':start,'hint':hint,'escaped':escaped}))


if __name__=='__main__':main()
