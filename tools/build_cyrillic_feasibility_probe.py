#!/usr/bin/env python3
"""Build an explicit-locale synthetic probe; preserve original assets and textures."""
import argparse
import json
import sys
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.build_cyrillic_font_patch import extend, sha

# Diagnostic letter pairs, not game translations or a complete target corpus.
SAMPLES = {
    'ru': 'Ёё Йй Жж Щщ Ыы Ээ Юю Яя',
    'uk': 'Ґґ Єє Іі Її Йй Ьь Юю Яя',
    'bg': 'Ѝѝ Йй Щщ Ъъ Ьь Юю Яя',
    'sr': 'Ђђ Јј Љљ Њњ Ћћ Џџ Жж Шш',
}


def build(locale, output):
    core.require(locale in SAMPLES, 'Explicit supported Cyrillic probe locale required')
    output = Path(output)
    core.require(not output.exists(), 'Choose a new probe output directory')
    source = core.validate_source(core.read_json(core.SOURCE))
    vendor = core.PROJECT/'resources/fonts/vendor/noto-serif'
    provenance = core.read_json(vendor/'provenance.json')
    donor = (vendor/'NotoSerif-variable.ttf').read_bytes()
    core.require(sha(donor) == provenance['files']['NotoSerif-variable.ttf']['sha256'], 'Donor changed')
    relative = 'sharedassets0.assets'
    original = (core.PROJECT/'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data'/relative).read_bytes()
    core.require(sha(original) == core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')[relative]['sha256'], 'Preview font baseline changed')
    required = {ord(c) for c in ''.join(SAMPLES.values())} | set(range(0x410, 0x450)) | {0x401, 0x451, 0x20}
    env = UnityPy.load(original)
    asset = next(obj.assets_file for obj in env.objects)
    before = {key: sha(obj.get_raw_data()) for key, obj in asset.objects.items()}
    fonts = []
    for path_id, family in [(358, 'VN Revival Serif Cyrl Probe'), (359, 'VN Revival Display Cyrl Probe')]:
        obj = asset.objects[path_id]
        tree = obj.read_typetree()
        raw = bytes(tree['m_FontData'])
        original_cmap = TTFont(BytesIO(raw)).getBestCmap()
        payload, report = extend(raw, donor, required, family)
        report.update(pathId=path_id, baselineMissing={code: ''.join(c for c in sample if ord(c) not in original_cmap) for code, sample in SAMPLES.items()})
        tree['m_FontData'] = list(payload)
        tree['m_FontNames'] = [family]
        tree['m_Name'] = family.replace(' ', '')
        obj.save_typetree(tree)
        fonts.append(report)
    rebuilt = asset.save()
    after_env = UnityPy.load(rebuilt)
    after = next(obj.assets_file for obj in after_env.objects)
    core.require(set(after.objects) == set(before), 'Native object inventory changed')
    changed = [key for key, obj in after.objects.items() if sha(obj.get_raw_data()) != before[key]]
    core.require(changed == [358, 359], 'Unexpected native object changes')
    for report in fonts:
        core.require(sha(bytes(after.objects[report['pathId']].read_typetree()['m_FontData'])) == report['fontSha256'], 'Font read-back mismatch')
    text = {'local/m1.json:L0020': SAMPLES[locale], 'local/m1.json:L0021': 'Helltaker [ENTER or A]'}
    authored = dict(locale=locale, sourceFingerprint=source['fingerprint'], translations={key: dict(sourceSha256=source['records'][key]['sourceSha256'], text=value) for key, value in text.items()})
    output.mkdir(parents=True)
    core.build_pack(source, locale, output/'pack', authored, 'probe')
    core.verify_pack(output/'pack')
    (output/relative).write_bytes(rebuilt)
    report = dict(status='static-sample-coverage-passed; runtime pending', locale=locale, samples=text,
                  asset=relative, sourceSha256=sha(original), patchSha256=sha(rebuilt),
                  sourceFingerprint=source['fingerprint'], fonts=fonts, changedObjects=changed,
                  verifiedNativeObjects=len(before), donorProvenance=provenance,
                  requiredCodepoints=sorted(required), builderSha256=sha(Path(__file__).read_bytes()),
                  extensionRecipeSha256=sha((core.PROJECT/'tools/build_cyrillic_font_patch.py').read_bytes()),
                  limits=['Synthetic letter-pair and mixed ASCII probe only; no complete locale corpus coverage.',
                          'No locale-specific Cyrillic locl shaping or donor kerning imported.',
                          'Runtime readability, both font roles and progression require separate evidence.',
                          'No original game writes or texture changes.'])
    (output/'patch.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    return dict(locale=locale, changedObjects=changed, addedGlyphs=[len(f['added']) for f in fonts], output=str(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', choices=sorted(SAMPLES), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.locale, args.output)))
