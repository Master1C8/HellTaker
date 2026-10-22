#!/usr/bin/env python3
"""Bind decoded scene indices to source lines; preserve all custom payloads."""
import argparse
import base64
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outcome_route(value, choice):
    """GoalSprite.Update: choice and ordinary continuation use different codes."""
    if value < 100:
        return {'kind': 'dialogue', 'index': value}
    if choice:
        return {'kind': 'widget' if value == 101 else 'no-dialogue-dispatch',
                'control': value}
    if value > 1000:
        return {'kind': 'dialogue', 'index': value - 1000, 'startsSong': True}
    actions = {101: 'restart', 102: 'advance', 103: 'quit', 104: 'advance-special',
               105: 'load-19', 666: 'restart-current', 555: 'widget'}
    return {'kind': actions.get(value, 'close-dialogue'), 'control': value}


def trigger_entries(chapter):
    """Possible OnTriggerEnter2D entries, without assuming a collision occurs."""
    if chapter == 'x':
        return [8]
    if chapter == 'xxx':
        return [10]
    if chapter == 'dlcIntro':
        return [0, 2]  # PlayerPrefs dlcProgress controls the entry.
    return [0]


def local_routes(elements, chapter):
    entries = trigger_entries(chapter)
    reached, pending, invalid = set(), list(entries), set()
    while pending:
        index = pending.pop()
        if index in reached:
            continue
        if not 0 <= index < len(elements):
            invalid.add(index)
            continue
        reached.add(index)
        element = elements[index]
        choice = element['talkText'][0] == -1
        # Dialogue.MoveNext dispatches choices using the talkText sentinel,
        # not by whether an oneliner array happens to be populated.
        values = element['outcome'] if choice else element['outcome'][:1]
        for value in values:
            route = outcome_route(value, choice)
            if route['kind'] == 'dialogue':
                pending.append(route['index'])
    return {'triggerEntries': entries, 'indices': sorted(reached),
            'invalidDialogueTargets': sorted(invalid),
            'outsideTriggerClosure': sorted(set(range(len(elements))) - reached),
            'boundary': 'OnTriggerEnter2D and Update only; widget callbacks, animation events, other external entry points and collision reachability are not certified.'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scenes', type=Path, required=True)
    ap.add_argument('--source', type=Path, default=Path('resources/source.json'))
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists():
        raise ValueError('Retain previous evidence; choose a new output')
    report = json.loads((args.scenes / 'report.json').read_text())
    if report['failures']:
        raise ValueError('Incomplete scene decoding')
    objects = json.loads((args.scenes / 'objects.json').read_text())
    strings = json.loads((args.scenes / 'string-fields.json').read_text())
    source = json.loads(args.source.read_text())
    tables = {k: base64.b64decode(v['rawBase64']).decode('utf-16').splitlines()
              for k, v in source['files'].items()}
    for table, lines in tables.items():
        for i, text in enumerate(lines):
            if source['records'][f'{table}:L{i + 1:04d}']['text'] != text:
                raise ValueError('Line decoder differs from canonical source export')
    graph, findings, protected_strings, routes = [], [], [], []
    for row in strings:
        cls, field = row['class'], row['field']
        if cls == 'GoalSprite' and field.startswith('dialogueArray[') and field.endswith('.achiev'):
            role = 'Steam achievement ID; dialogue coroutine calls SetAchievement'
        elif cls == 'Achiever' and field == 'achievement':
            role = 'Steam achievement ID; Achiever.Start calls SetAchievement'
        elif cls == 'AMDLoop' and field == 'attack':
            role = 'Animator trigger and comparison operand; AMDLoop.Start'
        elif cls == 'GoalSprite' and field == 'txtDir':
            role = 'File.ReadAllLines path suffix; GoalSprite.Start'
        elif cls == 'GoalSprite' and field == 'chapterNumber':
            role = 'Mixed display numeral/control identity; preserve original routing comparisons'
        elif cls == 'GoalSprite' and field == 'ritualNumber':
            role = 'PlayerPrefs key; dialogue coroutine calls SetInt'
        elif cls == 'Manager' and field == 'directory':
            role = 'Working-directory path; Manager.Awake overwrites with GetCurrentDirectory'
        elif cls == 'widgetScript_ch2' and field.startswith('roman['):
            role = 'Roman stage numeral; preserve stage identity/display number'
        else:
            raise ValueError('Unclassified serialized string field: ' + row['id'])
        protected_strings.append(dict(row, classification='preserve-exactly', reason=role))
    for obj in objects:
        if obj['class'] != 'GoalSprite':
            continue
        fields = obj['fields']
        local_route = local_routes(fields['dialogueArray'], fields['chapterNumber'])
        routes.append(dict(local_route, id=obj['id']))
        raw_path = fields['txtDir']
        table = raw_path.lstrip('/').replace('\\', '/').lstrip('/')
        if table not in tables:
            findings.append({'id': obj['id'], 'kind': 'unresolved-table', 'path': raw_path})
        if '\\' in raw_path:
            findings.append({'id': obj['id'], 'kind': 'source-path-anomaly',
                             'original': raw_path,
                             'note': 'Windows separator in macOS scene; reachability not established. Normalization is for analysis only; original is preserved.'})

        def binding(index, locator):
            if table not in tables:
                return {'index': index, 'sourceId': None, 'text': None, 'status': 'unresolved-table'}
            if not 0 <= index < len(tables[table]):
                findings.append({'id': obj['id'] + f':dialogueArray[{i}].' + locator,
                                 'kind': 'source-index-out-of-range', 'index': index,
                                 'table': table, 'physicalLines': len(tables[table]),
                                 'note': 'Original serialized value; reachability needs investigation. Do not repair by changing translation alignment.'})
                return {'index': index, 'sourceId': None, 'text': None, 'status': 'source-index-out-of-range'}
            return {'index': index, 'sourceId': f'{table}:L{index + 1:04d}',
                    'text': tables[table][index]}

        for i, element in enumerate(fields['dialogueArray']):
            talk = element['talkText']
            if not talk or len(talk) > 2:
                raise ValueError('Unsupported dialogue assembly: ' + obj['id'])
            refs = [binding(n, f'talkText[{j}]') for j, n in enumerate(talk)] if talk[0] != -1 else []
            choices = [binding(n, f'oneliner[{j}]') for j, n in enumerate(element['oneliner'])]
            if len(element['outcome']) != (len(choices) if choices else 1):
                raise ValueError('Choice/outcome cardinality mismatch')
            graph.append({'id': obj['id'] + f':dialogueArray[{i}]',
                          'table': table, 'speaker': binding(element['name'], 'name') if element['name'] not in (-1, 666) else None,
                          'speakerControlValue': element['name'], 'speech': refs,
                          'assembly': 'two lines joined with engine newline' if len(refs) == 2 else 'single line or control-only',
                          'choices': choices, 'outcomes': element['outcome'],
                          'outcomeRoutes': [outcome_route(n, talk[0] == -1) for n in element['outcome']],
                          'inTriggerClosure': i in local_route['indices'],
                          'achievementId': element['achiev'],
                          'reachability': 'not certified; serialized topology only'})
    result = {'schemaVersion': 1, 'status': 'needs-review' if findings else 'structural-binding-pass; reachability review pending',
              'sourceFingerprint': source['fingerprint'],
              'inputHashes': {str(p): sha(p) for p in (args.source, args.scenes / 'objects.json', args.scenes / 'string-fields.json')},
              'protectedObjects': [{'id': o['id'], 'class': o['class'], 'sha256': o['sha256']} for o in objects],
              'protectedStrings': protected_strings,
              'dialogueElements': graph, 'localRoutes': routes, 'findings': findings,
              'counts': {'protectedObjects': len(objects), 'protectedStrings': len(protected_strings),
                         'dialogueElements': len(graph), 'choicePanels': sum(bool(x['choices']) for x in graph),
                         'choiceLabels': sum(len(x['choices']) for x in graph), 'findings': len(findings)},
              'boundary': 'Source indices and cardinality validated. Translation meaning, actual route reachability and gameplay are not certified.',
              'scriptSha256': sha(Path(__file__))}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result['counts']))


if __name__ == '__main__':
    main()
