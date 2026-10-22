#!/usr/bin/env python3
"""Apply explicitly authored wording to pinned source IDs; never generate wording."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from helltaker_localization import core


def compile_wording(source, wording, locale):
    core.validate_source(source)
    core.require(wording['locale'] == locale, 'Wording locale mismatch')
    core.require(wording['sourceFingerprint'] == source['fingerprint'], 'Stale wording source')
    glossary = core.PROJECT / 'data/games/helltaker/locales' / (locale + '.json')
    core.require(core.sha(glossary.read_bytes()) == wording['glossarySha256'], 'Stale wording glossary')
    headers, shared, files = (wording[x] for x in ('headers', 'shared', 'files'))
    core.require(set(files) <= set(source['files']), 'Unknown wording file')
    used_headers, used_shared, used_explicit = set(), set(), set()
    translations = {}
    for key, record in source['records'].items():
        if record['role'] != 'visible-text':
            continue
        number = str(record['line'])
        explicit = files.get(record['path'], {})
        old = record['text']
        if number in explicit:
            text = explicit[number]
            used_explicit.add((record['path'], number))
        elif old in headers:
            text = headers[old]
            used_headers.add(old)
        elif old in shared:
            text = shared[old]
            used_shared.add(old)
        else:
            raise core.LocalizationError('Missing authored wording: ' + key)
        try:
            core.validate_text(record, text)
        except core.LocalizationError as error:
            raise core.LocalizationError(key + ': ' + str(error)) from error
        row = {'sourceSha256': record['sourceSha256'], 'text': text}
        if text == old:
            if old == '•  ???  •':
                reason = 'Anonymous source speaker label; preserve the reveal boundary.'
            elif old.strip('. ') == '':
                reason = 'Intentional silence/ellipsis with the same dramatic pause.'
            elif 'twitter.com' in old or 'pkaudio.info' in old:
                reason = 'Original credit name and link retained exactly for attribution.'
            else:
                raise core.LocalizationError('Unexplained unchanged wording: ' + key)
            row['unchangedReason'] = reason
        translations[key] = row
    expected_explicit = {(f, n) for f, rows in files.items() for n in rows}
    core.require(used_explicit == expected_explicit, 'Unused explicit wording row')
    core.require(used_headers == set(headers), 'Unused header wording')
    core.require(used_shared == set(shared), 'Unused shared wording')
    return {'schemaVersion': 1, 'locale': locale, 'sourceFingerprint': source['fingerprint'],
            'glossarySha256': wording['glossarySha256'], 'status': 'draft',
            'scope': 'All 47 external local/ and localHM/ tables; embedded assets not certified.',
            'translations': translations}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source_locale = core.read_json(core.SOURCE)['sourceLocale']
    parser.add_argument('--locale', required=True,
                        choices=[code for code in core.LOCALES if code != source_locale])
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = compile_wording(core.read_json(core.SOURCE), core.read_json(args.input), args.locale)
    core.atomic_write(args.output, core.json_bytes(result))
    print(json.dumps({'locale': args.locale, 'visibleRecords': len(result['translations']),
                      'status': result['status'], 'output': args.output}))
