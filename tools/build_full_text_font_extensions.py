"""Extend missing simple-script glyphs for every actual full-text font role.

Preserve original outlines/metrics. Complex-script shaping is a separate path.
"""
import argparse
from io import BytesIO
from pathlib import Path

import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from tools.build_cyrillic_font_patch import extend
from tools.verify_unity_roundtrip import metadata

REGIONS = {'zh': 'sc', 'zh-TW': 'tc', 'ja': 'jp', 'ko': 'kr'}
LOCALES = ['ru', 'uk', 'bg', 'sr', 'el', 'vi', *REGIONS]


def build(locale, data_root, coverage_path, output):
    core.require(locale in LOCALES, 'Explicit simple-script extension locale required')
    core.require(not output.exists() and core.PROJECT / 'build' in output.resolve().parents,
                 'Choose a new project build output')
    coverage = core.read_json(coverage_path)
    own = {f'translations/{locale}/translation.json', f'translations/{locale}/initial-translation.json',
           f'data/games/helltaker/locales/{locale}.json'}
    inputs = {}
    for name, digest in coverage['inputs'].items():
        if (name.startswith('translations/') or name.startswith('data/games/helltaker/locales/')) and name not in own:
            continue
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Font inventory input changed: ' + name)
        inputs[name] = digest
    vendor = core.PROJECT / 'resources/fonts/vendor' / ('noto-cjk' if locale in REGIONS else 'noto-serif')
    provenance_path = vendor / 'provenance.json'
    provenance = core.read_json(provenance_path)
    donor_name = 'NotoSansCJK' + REGIONS[locale] + '-Regular.otf' if locale in REGIONS else 'NotoSerif-variable.ttf'
    license_name = 'OFL-1.1.txt' if locale in REGIONS else 'OFL.txt'
    for name in (donor_name, license_name):
        core.require(core.sha((vendor / name).read_bytes()) == provenance['files'][name]['sha256'], 'Vendor resource changed')
    donor = (vendor / donor_name).read_bytes()
    native_path = core.PROJECT / 'evidence/unity-discovery-v2/source-files.json'
    native = core.read_json(native_path)
    raw = (data_root / 'sharedassets0.assets').read_bytes()
    core.require(core.sha(raw) == native['sharedassets0.assets']['sha256'], 'Original font asset changed')
    asset = next(o.assets_file for o in UnityPy.load(raw).objects)
    before = {pid: (o.class_id, o.type_id, o.get_raw_data()) for pid, o in asset.objects.items()}
    meta, selected, fonts, font_payloads = metadata(asset), {}, {}, {}
    for font_id, required_role in coverage['locales'][locale]['fonts'].items():
        required = set(required_role['requiredCodepoints'])
        if font_id == 'sharedassets21.assets:125':
            core.require(not required_role['missingCodepoints'], 'Segment font extension is not supported')
            original = (data_root / 'sharedassets21.assets').read_bytes()
            core.require(core.sha(original) == native['sharedassets21.assets']['sha256'], 'Segment font source changed')
            fonts[font_id] = {'changed': False, 'requiredCodepoints': sorted(required),
                              'fontSha256': coverage['originalFonts'][font_id]['fontSha256']}
            continue
        name, pid = font_id.split(':')
        core.require(name == 'sharedassets0.assets' and int(pid) in (358, 359), 'Unknown font role')
        pid = int(pid)
        tree = asset.objects[pid].read_typetree()
        original = bytes(tree['m_FontData'])
        core.require(core.sha(original) == coverage['originalFonts'][font_id]['fontSha256'], 'Original face changed')
        missing = set(required_role['missingCodepoints'])
        if missing:
            ranges = ((0x3000, 0x30FF), (0x3400, 0x9FFF), (0xAC00, 0xD7AF), (0xFF00, 0xFFEF)) if locale in REGIONS else (
                (0x0000, 0x024F), (0x0300, 0x052F), (0x1E00, 0x1FFF))
            family = 'VN Revival ' + locale + (' Body' if pid == 358 else ' Display')
            payload, detail = extend(original, donor, required, family, allowed_ranges=ranges,
                                     glyph_prefix='vnFull', allow_static_donor=locale in REGIONS,
                                     cubic_error=1.0 if locale in REGIONS else None)
            core.require({r['codepoint'] for r in detail['added']} == missing, 'Added glyph set differs')
            tree['m_FontData'], tree['m_Name'], tree['m_FontNames'] = list(payload), family.replace(' ', ''), [family]
            selected[pid] = asset.objects[pid].save_typetree(tree)
        else:
            payload, detail = original, {'sourceSha256': core.sha(original), 'fontSha256': core.sha(original),
                                         'added': [], 'existingOutlinesAndMetrics': 'unchanged original font'}
        checked = TTFont(BytesIO(payload))
        core.require(required <= set(checked.getBestCmap()), 'Full-role cmap remains incomplete')
        core.require(checked['hmtx'][checked.getBestCmap()[32]][0] > 0, 'Invalid space advance')
        checked.close()
        fonts[font_id] = dict(detail, changed=bool(missing), requiredCodepoints=sorted(required))
        font_payloads[f'font-{pid}.ttf'] = payload
    patched = asset.save()
    reopened = next(o.assets_file for o in UnityPy.load(patched).objects)
    core.require(metadata(reopened) == meta and set(reopened.objects) == set(before), 'Font native inventory changed')
    for pid, obj in reopened.objects.items():
        core.require((obj.class_id, obj.type_id) == before[pid][:2] and
                     obj.get_raw_data() == selected.get(pid, before[pid][2]), 'Unexpected native font object mutation')
        if pid in selected:
            core.require(obj.type.name == 'Font' and
                         core.sha(bytes(obj.read_typetree()['m_FontData'])) == fonts[f'sharedassets0.assets:{pid}']['fontSha256'],
                         'Reopened font differs')
    paths = [coverage_path.resolve(), provenance_path, vendor / donor_name, vendor / license_name,
             native_path, Path(__file__).resolve(), core.PROJECT / 'tools/build_cyrillic_font_patch.py',
             core.PROJECT / 'requirements-native.lock']
    for path in paths:
        inputs[str(path.relative_to(core.PROJECT))] = core.sha(path.read_bytes())
    output.mkdir(parents=True)
    core.atomic_write(output / 'sharedassets0.assets', patched)
    for name, payload in font_payloads.items():
        core.atomic_write(output / name, payload)
    for path, name in [(vendor / license_name, 'Donor-OFL.txt'),
                       (core.PROJECT / 'resources/fonts/licenses/crimsonpro-OFL.txt', 'CrimsonPro-OFL.txt'),
                       (core.PROJECT / 'resources/fonts/licenses/amiri-OFL.txt', 'Amiri-OFL.txt')]:
        core.atomic_write(output / 'licenses' / name, path.read_bytes())
        inputs[str(path.relative_to(core.PROJECT))] = core.sha(path.read_bytes())
    for name, digest in inputs.items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during font build')
    report = {'locale': locale, 'status': 'Full-role missing-glyph extension statically verified; not shaping/layout/native acceptance',
              'sourceFingerprint': coverage['sourceFingerprint'], 'inputs': inputs, 'fonts': fonts,
              'asset': 'sharedassets0.assets', 'sourceSha256': core.sha(raw), 'patchSha256': core.sha(patched),
              'changedObjects': sorted(selected), 'verifiedNativeObjects': len(before), 'allOtherObjectsByteExact': True,
              'donor': str((vendor / donor_name).relative_to(core.PROJECT)),
              'files': {p.relative_to(output).as_posix(): core.sha(p.read_bytes()) for p in output.rglob('*') if p.is_file()},
              'limits': ['No imported donor kerning/shaping tables. Complex-script locales are excluded.',
                         'CJK uses the explicit regional regular face; source body weight 500 is not synthesized.',
                         'One-unit CFF conversion bound is not pixel parity proof.',
                         'Full wrapping, bold, UI budgets, native readability and combined packaging remain pending.'],
              'gameLaunched': False, 'gameWrites': False, 'texturesChanged': False}
    core.atomic_write(output / 'font-extension.json', core.json_bytes(report))
    return {'locale': locale, 'added': sum(len(r.get('added', [])) for r in fonts.values()), 'objects': sorted(selected)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', required=True, choices=LOCALES)
    for key in ('data-root', 'coverage', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(build(args.locale, args.data_root, args.coverage, args.output))
