"""Reuse the pinned alphabet font for paired short/dense Turkish layout probes."""
import argparse
import json
from io import BytesIO
from pathlib import Path

import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core


def build(locale, variant, output):
    core.require(locale == 'tr', 'Explicit Turkish diagnostic locale required')
    core.require(variant in ('short', 'dense'), 'Unknown layout variant')
    output = Path(output)
    core.require(not output.exists(), 'Output already exists')
    base = core.PROJECT / 'build/alphabet-feasibility-ro-01'
    patch = core.read_json(base / 'patch.json')
    payload = (base / 'sharedassets0.assets').read_bytes()
    core.require(core.sha(payload) == patch['patchSha256'], 'Reviewed alphabet font changed')
    env = UnityPy.load(payload)
    asset = next(o.assets_file for o in env.objects)
    fonts = {pid: TTFont(BytesIO(bytes(asset.objects[pid].read_typetree()['m_FontData'])))
             for pid in (358, 359)}
    matrix_path = core.PROJECT / 'evidence/feasibility-matrix.json'
    matrix = core.read_json(matrix_path)
    coverage = []
    for row in matrix['locales']:
        if row['requirements'] != 'latin-and-diacritics' or row['locale'] == 'en':
            continue
        coverage.append({'locale': row['locale'], 'sample': row['sample'],
                         'missingByFont': {pid: sorted(set(map(ord, row['sample'])) - set(font.getBestCmap()))
                                           for pid, font in fonts.items()}})
    core.require(all(not missing for row in coverage for missing in row['missingByFont'].values()),
                 'Prepared font lacks a Latin matrix sample character')
    source = core.validate_source(core.read_json(core.SOURCE))
    text = {'local/m1.json:L0001': '•  İı Şş Ğğ Çç Öö Üü  •',
            'local/m1.json:L0002': 'İı Şş Ğğ Çç Öö Üü — İstanbul İzmir Iğdır Türkçe',
            'local/m1.json:L0003': 'Helltaker — END'}
    if variant == 'dense':
        text['local/m1.json:L0002'] += ' İstanbul İzmir Iğdır Türkçe İstanbul İzmir Iğdır Türkçe'
    for key, value in text.items():
        core.validate_text(source['records'][key], value)
        for font in fonts.values():
            core.require(set(map(ord, value)) <= set(font.getBestCmap()), 'Probe glyph missing')
    authored = {'locale': locale, 'sourceFingerprint': source['fingerprint'],
                'translations': {key: {'sourceSha256': source['records'][key]['sourceSha256'], 'text': value}
                                 for key, value in text.items()}}
    output.mkdir(parents=True)
    core.build_pack(source, locale, output / 'pack', authored, 'probe')
    core.verify_pack(output / 'pack')
    (output / 'sharedassets0.assets').write_bytes(payload)
    patch.update(locale=locale, samples=text, logicalSamples=text, displayNormalization='none',
                 variant=variant, builderSha256=core.sha(Path(__file__).read_bytes()),
                 reusedFontReportSha256=core.sha((base / 'patch.json').read_bytes()),
                 latinMatrixCoverage=coverage, matrixSha256=core.sha(matrix_path.read_bytes()),
                 status='static Latin sample coverage passed; paired layout runtime pending',
                 limits=['Exact reused alphabet font bytes; no new font or texture mutation.',
                         'Matrix sample coverage is not full target-corpus coverage or runtime acceptance.',
                         'Only Turkish short/dense runtime samples are authored here.',
                         'Dense variant intentionally challenges wrapping and trailing END visibility.'])
    (output / 'patch.json').write_text(json.dumps(patch, ensure_ascii=False, indent=2) + '\n')
    return {'locale': locale, 'variant': variant, 'fontPatchSha256': patch['patchSha256'],
            'matrixLocalesStaticallyCovered': len(coverage), 'output': str(output)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--locale', choices=['tr'], required=True)
    p.add_argument('--variant', choices=['short', 'dense'], required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(build(a.locale, a.variant, a.output)))
