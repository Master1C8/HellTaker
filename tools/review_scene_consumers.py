"""Verify exact serialized dialogue dispatch and source case consumer bindings."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.build_scene_contract import outcome_route

METHODS=['GoalSprite::Start','GoalSprite::Update','GoalSprite::ChoiceChange',
         'GoalSprite::OnTriggerEnter2D','GoalSprite::BackFromWidget',
         'GoalSprite+<Dialogue>d__58::MoveNext','Player::DialogueRestart','Player::Advance',
         'Player+<GameOver>d__43::MoveNext','widgetScript::OnEnable',
         'widgetScript::Update','widgetScript::ChapterChange']


def destinations(nodes, start):
    """Finite graph closure after a chosen option; no collision/entry claim."""
    pending=[start];seen=set();terminals=[]
    while pending:
        route=pending.pop()
        if route['kind']!='dialogue':
            if route not in terminals:terminals.append(route)
            continue
        index=route['index']
        core.require(0<=index<len(nodes),'Unresolved dialogue target')
        if index in seen:continue
        seen.add(index)
        pending.extend(nodes[index]['effectiveRoutes'])
    return dict(nodeIndices=sorted(seen),terminalRoutes=sorted(terminals,key=lambda x:json.dumps(x,sort_keys=True)),
                boundary='Finite local graph closure; cycles are visited once, external callbacks and collision reachability are separate.')


def case_binding(case):
    return core.fingerprint({k:case[k] for k in ['id','sourceBindings','componentBindings','dialogueNodes']})


def build():
    paths=['resources/source.json','resources/initial-text-classification.json',
           'evidence/scene-fields-v2/objects.json','evidence/scene-fields-v2/scene-contract-v4.json',
           'evidence/initial-runtime-reconciliation.json','resources/original-findings-review.json',
           'evidence/encoded-clue-review-01/contract-all-menus.json','evidence/ritual-contract-02.json',
           'evidence/audio-source-contract-01.json','evidence/scene-fields-v2/all-game-qualified-v2.il.txt']
    inputs={p:core.sha((core.PROJECT/p).read_bytes()) for p in paths}
    source=core.read_json(core.PROJECT/paths[0]);initial=core.read_json(core.PROJECT/paths[1])
    decoded=core.read_json(core.PROJECT/paths[2]);scene=core.read_json(core.PROJECT/paths[3])
    reconciliation=core.read_json(core.PROJECT/paths[4]);registry=core.read_json(core.PROJECT/'resources/special-scenes.json')
    for p,digest in reconciliation['bindings'].items():
        core.require(core.sha((core.PROJECT/p).read_bytes())==digest,'Initial consumer evidence changed')
    expected={r['id'] for r in initial['records'] if r['role']=='localize-display'}
    core.require(len(reconciliation['records'])==len(expected) and {r['id'] for r in reconciliation['records']}==expected,'Initial consumer scope mismatch')
    for row in reconciliation['records']:
        for alternative in row['runtimeSources']:
            core.require(source['records'][alternative['id']]['text']==alternative['text'],'Runtime alternative/source mismatch')
    bodies={}
    for part in (core.PROJECT/paths[-1]).read_text().split('\nMETHOD ')[1:]:
        name,_,body=part.partition('\n');core.require(name not in bodies,'Duplicate method');bodies[name]=body
    method_hashes={name:core.sha(bodies[name].encode()) for name in METHODS}
    goals={r['id']:r for r in decoded if r['class']=='GoalSprite'}
    contract={n['id']:n for n in scene['dialogueElements']}
    components={};choices=[]
    for key,row in sorted(goals.items()):
        fields=row['fields'];elements=fields['dialogueArray'];nodes=[]
        for index,element in enumerate(elements):
            node_id=f'{key}:dialogueArray[{index}]';node=contract[node_id]
            choice=element['talkText'][0]==-1
            core.require(node['outcomeRoutes']==[outcome_route(v,choice) for v in element['outcome']], 'Dispatch interpretation mismatch')
            if choice:
                counts=[len(fields[k]) for k in ['buttonTextArray','buttonAnimatorArray','buttonEffectArray']]
                core.require(counts==[len(element['oneliner'])]*3 and len(element['outcome'])==counts[0], 'Choice label/button/outcome cardinality mismatch')
                core.require(fields['maxIndex']==counts[0]-1,'Choice selector bounds mismatch')
            effective=element['outcome'] if choice else element['outcome'][:1]
            nodes.append(dict(id=node_id,mode='choice' if choice else 'speech',
                              effectiveRoutes=[outcome_route(v,choice) for v in effective],
                              sourceNodeSha256=core.sha(core.json_bytes(node))))
        for index,node in enumerate(nodes):
            if node['mode']!='choice':continue
            original=contract[node['id']]
            for option,route in enumerate(node['effectiveRoutes']):
                choices.append(dict(component=key,node=index,option=option,
                                    sourceId=original['choices'][option]['sourceId'],
                                    route=route,closure=destinations(nodes,route)))
        components[key]=dict(rawSha256=row['sha256'],nodes=nodes)
    core.require(sum(len(c['nodes']) for c in components.values())==len(contract),'Dialogue node coverage mismatch')
    case_reviews={c['id']:dict(bindingFingerprint=case_binding(c),components=sorted(c['componentBindings']),
                             sourceContract='Display-only row/object substitution with exact numeric routes and protected payloads.',
                             adapter='Preserve encoded art and ritual geometry; translate bound display fields only.' if c['id']=='abyss-ritual' else
                                     'Translate bound display fields; preserve native prefixes, row order, control sentinels and all outcomes.',
                             sourceStatus='consumer contract reviewed',localeDecision='pending',runtime='separate acceptance required')
                  for c in registry['cases']}
    return dict(schemaVersion=1,status='source-consumer-contracts-reviewed',inputSha256=inputs,
                recipeSha256=core.sha(Path(__file__).read_bytes()),methodSha256=method_hashes,
                components=components,choiceOptions=choices,cases=case_reviews,
                ordinaryContinuationControls={'101':{'restartArgument':1,'result':'load scene 1'},
                    '102':{'restartArgument':0,'result':'load scene 0'},
                    '104':{'restartArgument':-1,'result':'load current scene + 1'},
                    '105':{'restartArgument':19,'result':'load scene 19'},
                    '666':{'restartArgument':-2,'result':'reload current scene'},
                    '103':{'result':'Application.Quit'},'555':{'result':'activate serialized widget'}},
                initialDisplayFields=len(expected),
                sourceRules=['Names and speech use source row indices; two speech rows join with one newline.',
                             'Choice labels use oneliner indices; buttonEffectArray receives outcomes in the same order.',
                             'The talkText[0] == -1 sentinel selects choice dispatch, not the presence of an unused oneliner array.',
                             'Speaker control 666 changes presentation; anonymous display labels remain source text, not routing keys.',
                             'Choice control 101 opens the widget; other values >=100 have no dialogue dispatch in that branch.',
                             'Ordinary values >1000 subtract 1000 and request the background song; values <100 select a node.',
                             'Initial display values and runtime replacements remain distinct inventory occurrences.'],
                limits=['Static consumer/adapter acceptance, not target editorial review or real gameplay execution.',
                        'All component nodes remain included; no new claim of collision/global reachability.',
                        'Original invalid line references retain their separately reviewed dispositions.'],gameWrites=False,newTranslation=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    core.require(not a.output.exists(),'Choose a new report')
    r=build();core.atomic_write(a.output,core.json_bytes(r))
    print(json.dumps(dict(components=len(r['components']),nodes=sum(len(c['nodes']) for c in r['components'].values()),
                          choiceOptions=len(r['choiceOptions']),cases=len(r['cases']),initialFields=r['initialDisplayFields'])))
