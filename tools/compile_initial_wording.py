"""Bind authored initial UI wording to every native text ID; never generate wording."""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.classify_initial_text import validate_preserved

LEET_PLACEHOLDERS = {'•  REST4RT [R or RB]  •', '•  LIF3 ADVICE [L or LB]  •'}


def compile_wording(manifest, wording, locale):
    core.require(locale in core.LOCALES and locale != 'en', 'Explicit non-source locale required')
    core.require(wording['locale'] == locale, 'Initial wording locale mismatch')
    core.require(wording['sourceManifestSha256'] == core.sha(core.json_bytes(manifest)),
                 'Stale initial wording source')
    glossary = core.PROJECT / 'data/games/helltaker/locales' / (locale + '.json')
    core.require(wording['glossarySha256'] == core.sha(glossary.read_bytes()), 'Stale initial wording glossary')
    rows = manifest['records']
    core.require(len({row['id'] for row in rows}) == len(rows), 'Duplicate initial source ID')
    expected = {row['source'] for row in rows if row['role'] == 'localize-display'}
    core.require(set(wording['wording']) == expected, 'Initial wording coverage mismatch')
    adaptations = wording.get('leetAdaptations', {})
    core.require(isinstance(adaptations, dict) and set(adaptations) <= LEET_PLACEHOLDERS,
                 'Only classified initial leet placeholders allow an adaptation')
    for source, decision in adaptations.items():
        core.require(source in expected and isinstance(decision, dict) and
                     decision.get('status') == 'author-reviewed' and
                     decision.get('target') == wording['wording'][source] and
                     isinstance(decision.get('reason'), str) and bool(decision['reason'].strip()),
                     'Unreviewed or stale initial leet adaptation')
    values = {}
    for row in rows:
        if row['role'] == 'preserve-exactly':
            values[row['id']] = row['source']
        else:
            core.require(row['role'] == 'localize-display', 'Unknown initial text role')
            value = wording['wording'][row['source']]
            core.validate_text({'text': row['source']}, value)
            # These two serialized labels use word-internal letter substitutions,
            # not quantities or puzzle codes. A language without the Latin letter
            # joke needs an explicit reviewed adaptation bound to the exact target.
            core.require(row['source'] in adaptations or
                         re.findall(r'\d+', value) == re.findall(r'\d+', row['source']),
                         'Initial numeric/leet glyphs changed')
            if value == row['source']:
                core.require(bool(wording.get('unchangedReasons', {}).get(row['source'])),
                             'Unexplained unchanged initial wording')
            values[row['id']] = value
    validate_preserved(manifest, values)
    return dict(schemaVersion=1, locale=locale, kind='draft',
                sourceManifestSha256=wording['sourceManifestSha256'],
                glossarySha256=wording['glossarySha256'], values=values,
                status='complete initial-text draft; independent editorial and native acceptance pending')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', required=True, choices=[c for c in core.LOCALES if c != 'en'])
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    manifest = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
    result = compile_wording(manifest, core.read_json(args.input), args.locale)
    core.atomic_write(args.output, core.json_bytes(result))
    print(dict(locale=args.locale, totalFields=len(result['values']), **manifest['counts']))
