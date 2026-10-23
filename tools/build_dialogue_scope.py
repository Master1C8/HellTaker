#!/usr/bin/env python3
"""Derive the shared dialogue-only scope and preserve excluded source rows."""
import argparse
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core

DIALOGUE_ROLES = {'dialogue-body', 'speaker-header', 'choice-label'}
KNOWN_ROLES = DIALOGUE_ROLES | {'menu-label', 'volume-level', 'chapter-title',
                                'conditional-menu-label', 'credit-line', 'boss-title'}
MENU_CHOICES = {f'local/m1.json:L000{i}': text for i, text in
                [(5, 'NEW GAME'), (6, 'CHAPTER SELECT'), (7, 'EXIT')]}
INPUTS = ('resources/source.json', 'evidence/display-consumer-bindings-04.json',
          'resources/initial-text-classification.json', 'evidence/scene-fields-v2/objects.json',
          'resources/special-scenes.json')


def derive(source, bindings, initial, objects, special):
    core.validate_source(source)
    included, excluded, protected = {}, {}, {}
    for key, record in source['records'].items():
        if record['role'] != 'visible-text':
            protected[key] = record['sourceSha256']
            continue
        bound = bindings['external'][key]
        core.require(bound['sourceSha256'] == record['sourceSha256'], 'Stale consumer: ' + key)
        roles = {item['role'] for item in bound['runtimeBindings']}
        core.require(roles <= KNOWN_ROLES, 'Unknown consumer role: ' + key)
        if key in MENU_CHOICES:
            core.require(record['text'] == MENU_CHOICES[key], 'Changed menu choice: ' + key)
            core.require(all(item['origin'] == 'level0:414:dialogueArray[1]'
                             and item['role'] == 'choice-label'
                             for item in bound['runtimeBindings']) and bool(roles),
                         'Menu choice has another consumer: ' + key)
            reason = 'Main-menu action, despite using the dialogue choice renderer.'
        elif roles & DIALOGUE_ROLES:
            core.require(roles <= DIALOGUE_ROLES, 'Mixed UI/dialogue ownership: ' + key)
            included[key] = {'sourceSha256': record['sourceSha256'],
                             'runtimeBindings': bound['runtimeBindings']}
            continue
        elif roles:
            reason = 'Excluded UI consumer: ' + ', '.join(sorted(roles)) + '.'
        else:
            core.require(key in {'local/m.json:L0001', 'local/m.json:L0014',
                                 'localHM/hm_m.json:L0013'}, 'Unclassified record: ' + key)
            reason = 'Unbound menu/credit label in the verified source inventory.'
        excluded[key] = {'sourceSha256': record['sourceSha256'], 'reason': reason}
    initial_by_id = {r['id']: r for r in initial['records']}
    placeholders = {}
    for obj in objects:
        if obj['class'] != 'GoalSprite':
            continue
        fields = obj['fields']
        for pointer in [fields['nameText'], fields['dialogueText'], *fields['buttonTextArray']]:
            core.require(pointer['fileId'] == 0 and pointer['pathId'] != 0,
                         'Unresolved dialogue renderer pointer: ' + obj['id'])
            key = f"{obj['id'].split(':')[0]}:{pointer['pathId']}:m_Text"
            row = initial_by_id[key]
            core.require(row['role'] == 'preserve-exactly' and row['source'] in ('', '-'),
                         'New initial dialogue text requires scope review: ' + key)
            placeholders[key] = {'source': row['source'], 'rawSha256': row['rawSha256']}
    cases = {}
    for case in special['cases']:
        ids = set(case['sourceBindings'])
        cases[case['id']] = {'dialogueIds': sorted(ids & included.keys()),
                            'preservedContextIds': sorted(ids - included.keys()),
                            'invariant': case['invariant']}
    result = {'schemaVersion': 1, 'sourceFingerprint': source['fingerprint'],
              'scope': 'Dialogue, speaker names and story choices; preserve menus, settings and textures.',
              'included': included, 'excludedVisible': excluded, 'protectedRows': protected,
              'initialDialoguePlaceholders': placeholders, 'specialScenes': cases,
              'counts': {'localized': len(included), 'excludedVisible': len(excluded),
                         'protectedRows': len(protected), 'initialPlaceholders': len(placeholders)}}
    return result


def scope_translation(source, scope, authored):
    core.require(authored['sourceFingerprint'] == source['fingerprint'] == scope['sourceFingerprint'],
                 'Stale translation/scope')
    core.require(set(authored['translations']) >= set(scope['included']), 'Missing dialogue wording')
    visible = {key for key, row in source['records'].items() if row['role'] == 'visible-text'}
    core.require(set(authored['translations']) <= visible, 'Unknown translation row')
    result = copy.deepcopy(authored)
    result['status'] = 'draft'
    result['scope'] = scope['scope']
    result['dialogueScopeFingerprint'] = core.fingerprint(scope)
    result['translations'] = {}
    for key, record in source['records'].items():
        if key in scope['included']:
            row = copy.deepcopy(authored['translations'][key])
            core.require(row['sourceSha256'] == record['sourceSha256'], 'Stale authored row: ' + key)
            core.validate_text(record, row['text'])
            result['translations'][key] = row
        elif key in scope['excludedVisible']:
            result['translations'][key] = {'sourceSha256': record['sourceSha256'],
                                          'text': record['text'],
                                          'unchangedReason': scope['excludedVisible'][key]['reason']}
    return result


def load_scope():
    values = [core.read_json(core.PROJECT / p) for p in INPUTS]
    for path, expected in values[1]['inputs'].items():
        core.require(core.sha((core.PROJECT / path).read_bytes()) == expected,
                     'Stale binding dependency: ' + path)
    result = derive(*values)
    result['inputs'] = {p: core.sha((core.PROJECT / p).read_bytes()) for p in INPUTS}
    return values[0], result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--translation')
    parser.add_argument('--translation-output')
    args = parser.parse_args()
    core.require(bool(args.translation) == bool(args.translation_output), 'Supply both translation paths')
    source, scope = load_scope()
    translation = scope_translation(source, scope, core.read_json(args.translation)) if args.translation else None
    core.atomic_write(args.output, core.json_bytes(scope))
    if translation is not None:
        core.atomic_write(args.translation_output, core.json_bytes(translation))
    print(json.dumps(scope['counts']))
