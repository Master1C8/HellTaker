#!/usr/bin/env python3
"""Record the reviewed preserve-only roles of the pinned game assembly literals."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

IL = Path('evidence/scene-fields-v2/all-game-qualified-v2.il.txt')
PIN = '69a1cedd8c67db38ffd22be3934b4f6be63433a64aad274b693615319aba5e2e'


def classify(method, value, before, following):
    next_text = '\n'.join(following[:7])
    if method.startswith('SteamManager::'):
        return 'engine-object-name' if value == 'SteamManager' else 'diagnostic-exception-or-log'
    if value == '':
        return 'empty-display-reset-or-comparison'
    if value == '\n':
        assert method == 'GoalSprite+<Dialogue>d__58::MoveNext'
        return 'dialogue-line-separator'
    if method == 'widgetScript_ch2::.ctor':
        assert value in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII']
        return 'roman-phase-display'
    if method in ['Player::Start', 'Player::MinusWill']:
        assert value in ['XX', 'X', '0']
        return 'will-counter-symbol-or-padding'
    # The immediate consumer owns this literal, even when a later literal feeds
    # an animation or preference call in the same window (gigachain/spikeIgniter).
    if following and 'String::op_Equality' in following[0]:
        if any('chapterNumber' in line for line in before):
            return 'chapter-routing-key'
        return 'collision-tag-or-direction-key'
    if 'Animator::SetTrigger' in next_text or 'Animator::SetBool' in next_text:
        return 'animation-parameter'
    if 'Input::Get' in next_text:
        return 'input-binding'
    if 'PlayerPrefs::GetInt' in next_text or 'PlayerPrefs::SetInt' in next_text:
        # dlcIntro is compared before GetInt; its own operand is the following dlcProgress.
        if value != 'dlcIntro':
            return 'saved-preference-key'
    if 'File::ReadAllLines' in next_text:
        return 'source-table-path'
    if 'SteamUserStats::SetAchievement' in next_text:
        return 'achievement-id'
    if 'LayerMask::GetMask' in next_text:
        return 'physics-layer-name'
    if method == 'MainMenuStart::Awake' and value == 'xxx':
        return 'chapter-routing-key'
    raise ValueError(f'Unclassified literal: {method}: {value!r}')


def generate():
    raw = IL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    rows = []
    for block in raw.decode().split('\nMETHOD ')[1:]:
        lines = block.splitlines()
        method = lines[0]
        for i, line in enumerate(lines):
            if ' ldstr ' not in line:
                continue
            offset, encoded = line.split(' ldstr ', 1)
            value = json.loads(encoded)
            before, following = lines[max(1, i-2):i], lines[i+1:i+8]
            role = classify(method, value, before, following)
            rows.append({'id': f'{method}@{offset}', 'source': value, 'role': role,
                         'treatment': 'preserve-exactly', 'context': before + [line] + following})
    assert len(rows) == 177 and len({r['id'] for r in rows}) == 177
    return {'schemaVersion': 1, 'assemblySha256': '19da36048bcae55786e097ad2901ed4cab1937a9268628095218bfb9733819f7',
            'ilSha256': PIN, 'recipeSha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'counts': dict(collections.Counter(r['role'] for r in rows)), 'records': rows,
            'scope': 'All 177 ldstr occurrences in 439 inspected Assembly-CSharp methods; no additional translatable prose identified.',
            'limits': 'Does not classify arbitrary other assemblies, serialized fields or externally loaded tables. Diagnostics remain original engine logs/exceptions.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Preserve prior evidence; choose a new output')
    result = generate()
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(result['counts']))
