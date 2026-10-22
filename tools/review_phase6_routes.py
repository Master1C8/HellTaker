#!/usr/bin/env python3
"""Bound phase-six dialogue routes against original native and managed inputs."""
import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
IL_SHA = '69a1cedd8c67db38ffd22be3934b4f6be63433a64aad274b693615319aba5e2e'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def closure(nodes, seeds):
    """Model only the reviewed no-choice branch; reject unknown reachable forms."""
    pending = list(seeds)
    seen, terminals = set(), set()
    while pending:
        index = pending.pop()
        if not 0 <= index < len(nodes):
            raise ValueError('Dialogue node index outside array')
        if index in seen:
            continue
        seen.add(index)
        row = nodes[index]
        if row['oneliner'] or len(row['outcome']) != 1:
            raise ValueError('Unsupported reachable choice/branch shape')
        outcome = row['outcome'][0]
        # GoalSprite.Update: <100 calls Dialogue directly, >1000 subtracts
        # 1000 first. Values 100..1000 are control actions, not node indices.
        if outcome < 100:
            pending.append(outcome)
        elif outcome > 1000:
            pending.append(outcome - 1000)
        else:
            terminals.add(outcome)
    return sorted(seen), sorted(terminals)


def review(game):
    import UnityPy
    inputs = {}
    def read(name):
        raw = (PROJECT / name).read_bytes()
        inputs[name] = sha(raw)
        return json.loads(raw)
    decoded = read('evidence/scene-fields-v2/objects.json')
    entries = read('evidence/scene-fields-v2/entrypoints-v2.json')
    native = read('evidence/unity-discovery-v2/objects.json')
    files = read('evidence/unity-discovery-v2/source-files.json')
    contract = read('evidence/scene-fields-v2/scene-contract-v4.json')
    activation = read('evidence/scene-fields-v2/activation-sources-01.json')
    assert inputs['evidence/scene-fields-v2/activation-sources-01.json'] == '04945998bd506ada12868a0de03a77ab85eb1dcbd9e06fcd6af036f8f3c4f8e7'
    source = read('resources/source.json')
    il = (PROJECT / 'evidence/scene-fields-v2/all-game-qualified-v2.il.txt').read_bytes()
    assert sha(il) == IL_SHA
    inputs['evidence/scene-fields-v2/all-game-qualified-v2.il.txt'] = IL_SHA
    data = game / 'helltaker_osx.app/Contents/Resources/Data'
    for name, row in files.items():
        assert sha((data / name).read_bytes()) == row['sha256'], name
    assert entries['sourceObjectsSha256'] == inputs['evidence/scene-fields-v2/objects.json']
    assert entries['sourceManifestSha256'] == inputs['evidence/unity-discovery-v2/source-files.json']
    table = game / 'localHM/hm_6.json'
    assert sha(table.read_bytes()) == source['files']['localHM/hm_6.json']['sha256']
    lines = table.read_text(encoding='utf-16').splitlines()
    assert len(lines) == 11
    row = next(r for r in decoded if r['id'] == 'level26:1699')
    obj = next(o for o in UnityPy.load(str(data / 'level26')).objects if o.path_id == 1699)
    assert sha(obj.get_raw_data()) == row['sha256']
    fields = row['fields']
    assert fields['chapterNumber'] == 'I' and fields['widget']['pathId'] == 0
    assert fields['buttonEffectArray'] == [0, 0]
    nodes = fields['dialogueArray']
    ordinary, terminals = closure(nodes, [0])
    # Include every literal BackFromWidget entry in the whole game, even
    # though this scene has no widget. This over-approximation is deliberate.
    conservative, extra_terminals = closure(nodes, [0, 1, 2, 3, 5, 6, 8])
    assert ordinary == conservative == list(range(9))
    assert terminals == extra_terminals == [104]
    incoming = [r for r in entries['incomingGoalReferences'] if r['target'] == row['id']]
    assert incoming == [dict(id='level26:1647', **{'class':'LabScript'}, field='dialogue', target='level26:1699')]
    events = [e['functionName'] for c in entries['animationClips'] for e in c['events']]
    assert len(events) == 58 and not {'Dialogue','BackFromWidget'} & set(events)
    framework = collections.Counter(r.get('scriptClass') for r in native
                                    if r['type']=='MonoBehaviour' and r.get('scriptAssembly')!='Assembly-CSharp.dll')
    assert set(framework) == {'UnityEngine.UI.Image','UnityEngine.UI.Text','UnityEngine.UI.GraphicRaycaster',
                              'UnityEngine.UI.CanvasScaler','UnityEngine.EventSystems.EventSystem',
                              'UnityEngine.EventSystems.StandaloneInputModule'}
    findings = [f for f in contract['findings'] if f['id'].startswith('level26:1699:')]
    invalid = []
    reads = set()
    for i, node in enumerate(nodes):
        assert node['name'] in (-1,0,1)
        refs = node['talkText'] + ([node['name']] if node['name'] >= 0 else [])
        if i in conservative:
            assert all(0 <= index < len(lines) for index in refs)
            reads.update(refs)
        for j, index in enumerate(node['talkText']):
            if not 0 <= index < len(lines):
                assert i not in conservative
                invalid.append(f'level26:1699:dialogueArray[{i}].talkText[{j}]')
    assert set(invalid) == {f['id'] for f in findings} and len(invalid) == 11
    methods = {part.splitlines()[0]: part for part in il.decode().split('\nMETHOD ')[1:]}
    callsites = {name: [line for line in body.splitlines()[1:] if 'call' in line and
                        ('GoalSprite::Dialogue' in line or 'GoalSprite::BackFromWidget' in line)]
                 for name, body in methods.items()}
    callsites = {name: lines for name, lines in callsites.items() if lines}
    assert set(callsites) == {'GoalSprite::Update','GoalSprite::OnTriggerEnter2D','GoalSprite::BackFromWidget',
                             'widgetScript::Update','widgetScript_ch2::Update'}
    widget_entries = []
    for method in ('widgetScript::Update','widgetScript_ch2::Update'):
        instructions = methods[method].splitlines()[1:]
        for i, instruction in enumerate(instructions):
            if 'callvirt GoalSprite::BackFromWidget' in instruction:
                previous = instructions[i-1].split()[1:]
                assert len(previous) == 1 and previous[0].startswith('ldc.i4.')
                widget_entries.append(int(previous[0].removeprefix('ldc.i4.')))
    assert sorted(widget_entries) == [1,2,3,5,6]
    assert 'stfld dialogueArray' not in il.decode() and 'stfld outcome' not in il.decode()
    chapter_writes = [name for name,body in methods.items() if 'stfld chapterNumber' in body]
    assert chapter_writes == ['MainMenuStart::Awake']
    menu_starters = [r for r in decoded if r['class'] == 'MainMenuStart']
    assert len(menu_starters) == 1 and menu_starters[0]['id'] == 'level0:403'
    assert menu_starters[0]['fields']['menuDialogue'] == {'fileId':0, 'pathId':414}
    menu_obj = next(o for o in UnityPy.load(str(data / 'level0')).objects if o.path_id == 403)
    assert sha(menu_obj.get_raw_data()) == menu_starters[0]['sha256']
    return dict(schemaVersion=1, status='bounded-static-dormant: all eleven phase-six invalid references lie outside reviewed routes',
                inputs=inputs, recipeSha256=sha(Path(__file__).read_bytes()), gameWrites=False,
                originalNativeFilesVerified=len(files), componentSha256=row['sha256'],
                phase6TableSha256=sha(table.read_bytes()), tablePhysicalLines=len(lines),
                initialEntry=0, conservativeEntries=[0,1,2,3,5,6,8], reachableNodes=conservative,
                terminalControls=terminals, reachableTableIndices=sorted(reads),
                nodes=[dict(index=i, name=n['name'], talkText=n['talkText'], outcome=n['outcome'],
                            reachable=i in conservative) for i,n in enumerate(nodes)],
                findingIds=invalid, incomingReferences=incoming, callsites=callsites,
                widgetEntryConstants=sorted(widget_entries), chapterNumberWriteMethods=chapter_writes,
                chapterNumberMutationScope=dict(component='level0:403', target='level0:414',
                                                value='xxx', phase6Targeted=False),
                animationEventNames=sorted(set(events)), frameworkComponents=dict(framework),
                disposition='Preserve dormant original data; do not invent missing lines or translate phantom source entries.',
                limits=['Static bound for the inspected original game code and serialized scene; not arbitrary external code.',
                        'Full phase-six gameplay remains untested.',
                        'Activation/Graphic event review is a separately hashed input; this tool does not rerun its full scan.'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Choose a new report path')
    result = review(args.game_root.resolve())
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:result[k] for k in ('status','reachableNodes','reachableTableIndices','terminalControls')}))
