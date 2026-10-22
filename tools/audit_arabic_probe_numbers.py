"""Reproduce a numeric-order limitation in the diagnostic Arabic shaping recipe.

Read-only: compare its guessed direction with explicit LTR for a pure digit run.
This is not a mixed-text bidi implementation or a game rendering acceptance test.
"""
import json
from pathlib import Path
from io import BytesIO
import importlib.metadata
import UnityPy
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from helltaker_localization import core


def audit():
    asset_path = core.PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets'
    raw = asset_path.read_bytes()
    expected = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256']
    core.require(core.sha(raw) == expected, 'Preview is not restored to the original font asset')
    env = UnityPy.load(raw)
    asset = next(o.assets_file for o in env.objects)
    donor = bytes(asset.objects[359].read_typetree()['m_FontData'])
    face = TTFont(BytesIO(donor))
    order = face.getGlyphOrder()
    cmap = face.getBestCmap()
    font = hb.Font(hb.Face(donor))
    cases = []
    for text in ['١٢٣', '۱۲۳']:
        directions = []
        for direction in [None, 'ltr']:
            buffer = hb.Buffer()
            buffer.add_str(text)
            buffer.guess_segment_properties()
            buffer.language = 'ar'  # Exact original diagnostic recipe setting.
            if direction is not None:
                buffer.direction = direction
            hb.shape(font, buffer)
            directions.append({'direction': buffer.direction,
                'clusters': [x.cluster for x in buffer.glyph_infos],
                'glyphs': [order[x.codepoint] for x in buffer.glyph_infos]})
        expected_glyphs = [cmap[c] for c in map(ord, text)]
        core.require(directions[0]['glyphs'] == expected_glyphs[::-1], 'Original failure hypothesis changed')
        core.require(directions[1]['glyphs'] == expected_glyphs, 'LTR digit control failed')
        cases.append({'logical': text, 'expectedLeftToRightGlyphs': expected_glyphs,
                      'originalGuess': directions[0], 'explicitLtrControl': directions[1]})
    return {'status': 'diagnostic-recipe-numeric-order-limitation-confirmed',
        'sourceAssetSha256': core.sha(raw), 'donorFontSha256': core.sha(donor),
        'recipeSha256': core.sha((core.PROJECT / 'tools/build_arabic_cluster_probe.py').read_bytes()),
        'uharfbuzzVersion': importlib.metadata.version('uharfbuzz'), 'cases': cases,
        'scope': 'Original script guesses RTL for each Arabic-range span, including pure digit runs; its four-word accepted sample contains no digits.',
        'limits': ['Static HarfBuzz output only; no new game launch or font mutation.',
                   'Explicit LTR is a positive control for pure digits, not a fix for complete mixed paragraphs.',
                   'No implication that the previously reviewed four Arabic words failed.']}


if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
