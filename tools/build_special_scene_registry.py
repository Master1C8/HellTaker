"""Bind authored source case decisions to exact text, scene and preserved assets.

The builder proves bindings and closure, not editorial quality or runtime reachability.
"""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core

DEPENDENCIES = [
    'resources/source.json','resources/localization-inventory.json',
    'resources/initial-text-classification.json','resources/original-findings-review.json',
    'evidence/scene-fields-v2/scene-contract-v4.json',
    'evidence/initial-runtime-reconciliation.json',
    'evidence/encoded-clue-review-01/contract-all-menus.json',
    'evidence/encoded-clue-review-01/visual-review.json','evidence/ritual-contract-02.json',
    'resources/embedded-text-policy.json',
    'evidence/audio-source-contract-01.json',
]


def source_ids(node):
    rows = [node.get('speaker')] + node.get('speech',[]) + node.get('choices',[])
    return {r['sourceId'] for r in rows if r and r.get('sourceId')}


def build():
    plan_path=core.PROJECT/'resources/special-scene-plan.json'
    plan=core.read_json(plan_path)
    inputs={p:core.read_json(core.PROJECT/p) for p in DEPENDENCIES}
    audio=inputs['evidence/audio-source-contract-01.json']
    core.require(audio['gameWrites'] is False,'Audio discovery changed the game')
    for path,digest in audio['inputSha256'].items():
        core.require(core.sha((core.PROJECT/path).read_bytes())==digest,'Audio evidence input changed: '+path)
    source=core.validate_source(inputs['resources/source.json'])
    inventory=inputs['resources/localization-inventory.json']
    initial=inputs['resources/initial-text-classification.json']
    scene=inputs['evidence/scene-fields-v2/scene-contract-v4.json']
    core.require(scene['sourceFingerprint']==source['fingerprint'],'Scene/source mismatch')
    core.require(plan['steamBuildId']==inventory['steamBuildId'],'Plan/build mismatch')
    case_ids=[c['id'] for c in plan['cases']]
    core.require(len(case_ids)==len(set(case_ids)),'Duplicate case ID')
    records=source['records']
    initial_by_id={r['id']:r for r in initial['records']}
    nodes=scene['dialogueElements']
    core.require(len({n['id'] for n in nodes})==len(nodes),'Duplicate dialogue node')
    native={r['id']:r for r in scene['protectedObjects']}
    cases=[]
    for definition in plan['cases']:
        seeds=definition['seedIds']
        core.require(len(seeds)==len(set(seeds)),'Duplicate seed ID')
        core.require(set(seeds)<=set(records),'Unknown source seed')
        core.require(set(definition['tables'])<=set(source['files']),'Unknown source table')
        selected=set(seeds)|{k for k,r in records.items() if r['path'] in definition['tables']}
        components={n['id'].split(':dialogueArray')[0] for n in nodes if source_ids(n)&selected}
        closure=[n for n in nodes if n['id'].split(':dialogueArray')[0] in components]
        selected.update(k for n in closure for k in source_ids(n))
        core.require(selected<=set(records),'Unknown source ID in scene closure')
        native_ids=sorted(r['id'] for r in initial['records'] if r['role']=='localize-display') if definition['initialValues']=='all-display' else definition['initialValues']
        core.require(set(native_ids)<=set(initial_by_id),'Unknown initial field')
        bindings={k:dict(sha256=records[k]['sourceSha256'],role=records[k]['role']) for k in sorted(selected)}
        bindings.update({k:dict(rawSha256=initial_by_id[k]['rawSha256'],valueSha256=core.sha(initial_by_id[k]['source'].encode()),role=initial_by_id[k]['role']) for k in native_ids})
        case={k:v for k,v in definition.items() if k not in ('tables','seedIds','initialValues')}
        case.update(seedIds=sorted(set(seeds)|{k for k,r in records.items() if r['path'] in definition['tables']}),
                    sourceBindings=bindings,
                    componentBindings={k:native[k]['sha256'] for k in sorted(components)},
                    dialogueNodes=[dict(id=n['id'],sha256=core.sha(core.json_bytes(n)),
                                        sourceIds=sorted(source_ids(n)),
                                        choices=[dict(sourceId=c.get('sourceId'),index=c['index']) for c in n['choices']],
                                        outcomes=n['outcomes'],outcomeRoutes=n['outcomeRoutes']) for n in closure],
                    sourceFindings=[r['id'] for r in scene['findings'] if r['id'].split(':dialogueArray')[0] in components],
                    statuses=dict(sourceAnalysis='semantic group reviewed; serialized closure bound',
                                  editorial='locale decision and independent review pending',
                                  adapter='existing table or initial-object mechanism; per-case acceptance pending',
                                  structural='exact source bindings generated',runtime='not established by registry'))
        if case['id']=='abyss-ritual':
            case['preservedDependencyReports']=['evidence/encoded-clue-review-01/contract-all-menus.json',
                                              'evidence/encoded-clue-review-01/visual-review.json','evidence/ritual-contract-02.json']
        cases.append(case)
    covered={k for c in cases for k in c['sourceBindings']}
    routine=[]
    for group in plan['routineGroups']:
        core.require(len(group['ids'])==len(set(group['ids'])) and set(group['ids'])<=set(records),'Invalid routine source IDs')
        routine.append(dict(id=group['id'],reason=group['reason'],
                            sourceBindings={k:records[k]['sourceSha256'] for k in group['ids']}))
        covered.update(group['ids'])
    result=dict(schemaVersion=1,game='helltaker',steamBuildId=plan['steamBuildId'],
                status='source registry bound; full source and locale decision gates remain needs-review',
                inventoryPath='resources/localization-inventory.json',sourceFingerprint=source['fingerprint'],
                inputSha256={p:core.sha((core.PROJECT/p).read_bytes()) for p in DEPENDENCIES},
                planSha256=core.sha(plan_path.read_bytes()),recipeSha256=core.sha(Path(__file__).read_bytes()),
                discoveryCoverage=plan['sourceReview'],pendingFamilies=plan['pendingFamilies'],
                audioContract=dict(path='evidence/audio-source-contract-01.json',clips=len(audio['clips']),
                                   audioSources=len(audio['audioSources']),customClipReferences=len(audio['customClipReferences']),
                                   videoObjects=len(audio['videoObjects']),policy=audio['policy'],limits=audio['limits']),
                excludedScope=plan['excludedScope'],cases=cases,routineGroups=routine,
                uncoveredExternalIds=sorted(set(records)-covered),
                uncoveredInitialDisplayIds=sorted({r['id'] for r in initial['records'] if r['role']=='localize-display'}-covered),
                limits=['Serialized closure includes all nodes of each intersecting component, including dormant nodes; it is not proof of reachability.',
                        'Invalid original references remain in the linked findings ledger; missing words are not invented.',
                        'No target wording, game data or texture is changed; case membership does not establish target editorial acceptance.'])
    result['fingerprint']=core.fingerprint(result)
    return result


def verify(registry):
    core.require(registry==build(),'Special-scene registry differs from current complete source/closure bindings')
    return {'status':'bindings-verified','cases':len(registry['cases']),
            'uncoveredExternalIds':len(registry['uncoveredExternalIds']),
            'uncoveredInitialDisplayIds':len(registry['uncoveredInitialDisplayIds']),
            'editorialAcceptance':False,'runtimeAcceptance':False,'fingerprint':registry['fingerprint']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path);p.add_argument('--verify',type=Path)
    a=p.parse_args()
    if a.verify:result=verify(core.read_json(a.verify))
    else:
        core.require(a.output is not None and not a.output.exists(),'Choose a new registry output')
        registry=build();result=verify(registry);core.atomic_write(a.output,core.json_bytes(registry))
    print(json.dumps(result))
