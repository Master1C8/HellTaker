"""Build a recognizable appended-row opening diagnostic, not a translation."""
import argparse
import base64
import json
from pathlib import Path
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows
from tools.build_dialogue_scene_plan import build


def create(output):
    output = output.resolve()
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents, 'Choose a new build output')
    source = core.validate_source(core.read_json(core.SOURCE))
    keys = ['local/m1.json:L0020', 'local/m1.json:L0021']
    values = ['COMPILED FIRST LINE', source['records'][keys[1]]['text']]
    for key, value in zip(keys, values):
        core.validate_text(source['records'][key], value)
    block = {'nodeId': 'level0:414:dialogueArray[8]', 'indices': [19, 20],
             'expectedSourceRows': [source['records'][key]['text'] for key in keys],
             'records': [{'id': key, 'text': value} for key, value in zip(keys, values)],
             'lines': [{'sourceId': key, 'logical': value, 'startUtf16': 0,
                        'endUtf16': len(value.encode('utf-16-le')) // 2} for key, value in zip(keys, values)]}
    raw = base64.b64decode(source['files']['local/m1.json']['rawBase64'])
    payload, plan = append_display_rows(raw, core.sha(raw), [block])
    plan.update(sourceFingerprint=source['fingerprint'], sourceId=keys[0],
                scope='Synthetic opening route; confirms appended table rows and native two-slot assembly, not long-line fitting.',
                recipeSha256=core.sha(Path(__file__).read_bytes()))
    directory = output / 'plan'
    directory.mkdir(parents=True)
    (directory / 'compiled-table.bin').write_bytes(payload)
    (directory / 'review.json').write_text(json.dumps(plan, indent=2) + '\n')
    return build(directory, output / 'candidate')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(create(args.output), indent=2))
