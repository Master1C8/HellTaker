"""Build a controlled opening-screen separator pair without changing native assets."""
import argparse
import base64
import json
from pathlib import Path
from helltaker_localization import core

SOURCE_ID = 'local/m1.json:L0020'


def build(output):
    output = Path(output)
    core.require(not output.exists(), 'Retain prior probe outputs')
    source = core.validate_source(core.read_json(core.SOURCE))
    binding_path = core.PROJECT / 'evidence/display-consumer-bindings-04.json'
    bindings = core.read_json(binding_path)
    core.require(bindings['inputs']['resources/source.json'] == core.sha(core.SOURCE.read_bytes()),
                 'Consumer source binding changed')
    consumers = bindings['external'][SOURCE_ID]['runtimeBindings']
    core.require(len(consumers) == 1 and consumers[0]['renderer'] == 'level0:458',
                 'Opening renderer requires review')
    output.mkdir(parents=True)
    variants = {}
    for name, separator in [('space', ' '), ('line-separator', '\u2028')]:
        value = 'UPPER' + separator + 'LOWER'
        authored = {'locale': 'en', 'sourceFingerprint': source['fingerprint'], 'translations': {
            SOURCE_ID: {'sourceSha256': source['records'][SOURCE_ID]['sourceSha256'], 'text': value}}}
        pack = output / name
        manifest = core.build_pack(source, 'en', pack, authored, 'probe')
        core.verify_pack(pack)
        changed = []
        for filename, original in source['files'].items():
            before = core.split_table(base64.b64decode(original['rawBase64']))
            after = core.split_table((pack / 'files' / filename).read_bytes())
            core.require(len(before) == len(after), 'Row count changed')
            for index, (old, new) in enumerate(zip(before, after), 1):
                core.require(old[1] == new[1], 'Table framing changed')
                if old[0] != new[0]:
                    changed.append(f'{filename}:L{index:04d}')
        core.require(changed == [SOURCE_ID], 'Unexpected probe mutation')
        variants[name] = {'pack': name, 'fingerprint': manifest['fingerprint'],
                          'text': value, 'changedSourceIds': changed}
    report = {'status': 'paired probe built; native rendering untested', 'variants': variants,
              'sourceFingerprint': source['fingerprint'], 'consumer': consumers[0],
              'bindingSha256': core.sha(binding_path.read_bytes()),
              'recipeSha256': core.sha(Path(__file__).read_bytes()),
              'coreSha256': core.sha(Path(core.__file__).read_bytes()),
              'reviewProtocol': [
                  'Capture each opening without advancing using the existing isolated runner.',
                  'Compare UPPER and LOWER baselines; only the separator differs between packs.',
                  'Review the unchanged following ENTER/A prompt for clipping or overlap.',
                  'A visible break does not certify full dialogue fit or continuation.',
                  'Do not advance using an opening guard trained on a different text sample.'],
              'limits': ['English technical labels are not locale translations.',
                         'No font, texture, scene, engine or installed game writes.',
                         'This pair does not approve U+2028 for production wrapping.']}
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
