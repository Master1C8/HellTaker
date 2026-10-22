#!/usr/bin/env python3
"""Classify all serialized text without excluding dormant display strings."""
import argparse
import hashlib
import json
from pathlib import Path

PRESERVED = {'', '-', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII',
             'IX', 'X', 'XX', 'EX', '1', '32', '30', '00'}
DISPLAY = {
    'High': ('Volume-level label, including disabled duplicates.', 'local/m.json:L0018'),
    '•  paus  •': ('Pause title placeholder; assigned from menuTxt[4].', 'local/m.json:L0005'),
    'res': ('Resume-button placeholder; assigned from menuTxt[8].', 'local/m.json:L0009'),
    'rest': ('Fifth menu-button placeholder; normal skip-puzzle text has DLC overrides.', 'local/m.json:L0010'),
    'ext': ('Main-menu-button placeholder; assigned from menuTxt[7].', 'local/m.json:L0008'),
    'mus': ('Music-button placeholder; assigned from menuTxt[5].', 'local/m.json:L0006'),
    'snd': ('Sound-button placeholder; assigned from menuTxt[6].', 'local/m.json:L0007'),
    '•  REST4RT [R or RB]  •': ('Initial leetspeak differs from runtime RESTART; preserve controls, reconcile display mapping explicitly.', 'local/m.json:L0003'),
    '•  LIF3 ADVICE [L or LB]  •': ('Initial leetspeak differs from runtime LIFE ADVICE; preserve controls, reconcile display mapping explicitly.', 'local/m.json:L0004'),
    'Chapter II - The Love-Starved Demon': ('Initial title differs semantically from runtime The Lustful Demon. Keep this source distinction recorded; do not silently identify the two.', 'local/m2.json:L0002'),
    'XX. Chains of X': ('Initial boss-title placeholder; currentLevel selects actual chain title at runtime.', None),
}


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def classify():
    mapping=Path('evidence/initial-text-consumers-01.json')
    source=Path('resources/source.json')
    il=Path('evidence/scene-fields-v2/all-game-qualified-v2.il.txt')
    data=json.loads(mapping.read_text());external=json.loads(source.read_text())
    assert sha(il)==data['consumerIlSha256']
    code=il.read_text()
    assert 'Text::get_text' not in code and 'TextMesh::get_text' not in code
    records=[]
    for row in data['renderers']:
        text=row['text']
        if text in PRESERVED:
            role='preserve-exactly';reason='Empty value, neutral placeholder, Roman/chapter marker or numeric initial value.';reference=None
        elif text in DISPLAY:
            role='localize-display';reason,reference=DISPLAY[text]
        else: raise ValueError('Unclassified initial text: '+row['id'])
        record={'id':row['id'],'source':text,'rawSha256':row['rawSha256'],'role':role,'reason':reason}
        if reference:
            record['relatedExternalRecord']={'id':reference,'source':external['records'][reference]['text'],
                                             'sha256':external['records'][reference]['sourceSha256']}
            record['mappingStatus']='Related runtime value, not an automatic replacement or claim of literal source equivalence.'
        records.append(record)
    assert len(records)==735 and len({r['id'] for r in records})==735
    return {'schemaVersion':1,'game':'helltaker','steamBuildId':'6791993',
            'bindings':{'consumerMapSha256':sha(mapping),'externalSourceSha256':sha(source),'ilSha256':sha(il),'recipeSha256':sha(Path(__file__))},
            'records':records,'preserveExactly':{r['id']:r['source'] for r in records if r['role']=='preserve-exactly'},
            'counts':{'total':735,'localizeDisplay':sum(r['role']=='localize-display' for r in records),
                      'preserveExactly':sum(r['role']=='preserve-exactly' for r in records)},
            'decision':'Include all 150 High labels, including 90 inactive duplicates, as display text. Do not omit any based on assumed permanent inactivity.',
            'evidence':'Every item is a decoded UI.Text or TextMesh m_Text field. No Text/TextMesh get_text calls occur in the inspected game assembly. Classification does not depend on proving when a label becomes visible.',
            'limits':['This closes field-role classification only, not target wording or initial-to-runtime consistency.',
                      'All initial display fields remain in the denominator even if overwritten or inactive.',
                      'Runtime paths, other assemblies, native animation behavior and complete game source acceptance are separate checks.',
                      'No localization patch or game modification is produced.']}


def validate_preserved(manifest, target):
    expected={r['id'] for r in manifest['records']}
    if set(target)!=expected: raise ValueError('Target must contain every initial text ID exactly once')
    for key,value in target.items():
        if not isinstance(value,str): raise ValueError('Non-string target: '+key)
    for key,value in manifest['preserveExactly'].items():
        if target[key]!=value: raise ValueError('Preserve-exactly mismatch: '+key)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists(): raise ValueError('Use a new manifest path')
    result=classify()
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result['counts']))


if __name__=='__main__': main()
