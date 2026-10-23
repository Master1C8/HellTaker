"""Verify authored text coverage for the shared all-locale scope; no editorial acceptance."""
import argparse
from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.compile_initial_wording import compile_wording as compile_initial


def inventory():
    source = core.validate_source(core.read_json(core.SOURCE))
    manifest_path = core.PROJECT / 'resources/initial-text-classification.json'
    initial = core.read_json(manifest_path)
    request = core.read_json(core.PROJECT / 'CHECKPOINT.json')['currentRequest']
    locales = request['targetLocales']
    core.require(len(locales) == len(set(locales)) and
                 set(locales) == set(core.LOCALES) - {source['sourceLocale']}, 'Target catalog mismatch')
    external_required = sum(row['role'] == 'visible-text' for row in source['records'].values())
    initial_required = sum(row['role'] == 'localize-display' for row in initial['records'])
    results = {}
    for locale in locales:
        root = core.PROJECT / 'translations' / locale
        glossary = core.PROJECT / 'data/games/helltaker/locales' / (locale + '.json')
        row = dict(externalAuthored=0, externalRequired=external_required,
                   initialAuthored=0, initialRequired=initial_required,
                   glossarySha256=core.sha(glossary.read_bytes()),
                   independentEditorial='pending', runtime='No new launch; prior evidence applies only to its pinned subsets.')
        wording_path = root / 'wording.json'
        if wording_path.exists():
            compiled = compile_wording(source, core.read_json(wording_path), locale, partial=True)
            target_path = root / 'translation.json'
            core.require(compiled['translations'] == core.read_json(target_path)['translations'],
                         'Stored external draft differs from authored wording: ' + locale)
            row.update(externalAuthored=len(compiled['translations']),
                       wordingSha256=core.sha(wording_path.read_bytes()),
                       translationSha256=core.sha(target_path.read_bytes()))
        initial_path = root / 'initial-wording.json'
        if initial_path.exists():
            compiled = compile_initial(initial, core.read_json(initial_path), locale)
            target_path = root / 'initial-translation.json'
            core.require(core.json_bytes(compiled) == target_path.read_bytes(),
                         'Stored initial draft differs from authored wording: ' + locale)
            row.update(initialAuthored=initial_required, initialWordingSha256=core.sha(initial_path.read_bytes()),
                       initialTranslationSha256=core.sha(target_path.read_bytes()))
        results[locale] = row
    paths = [core.SOURCE, manifest_path, Path(__file__).resolve(),
             core.PROJECT / 'helltaker_localization/core.py',
             core.PROJECT / 'tools/compile_translation.py', core.PROJECT / 'tools/compile_initial_wording.py']
    return dict(scope=request['scope'], sourceFingerprint=source['fingerprint'],
        requestSha256=core.sha(core.json_bytes(request)), inputSha256={str(p.relative_to(core.PROJECT)): core.sha(p.read_bytes()) for p in paths},
        locales=results, authoredExternal=sum(row['externalAuthored'] for row in results.values()),
        authoredInitial=sum(row['initialAuthored'] for row in results.values()),
        requiredExternal=len(locales)*external_required, requiredInitial=len(locales)*initial_required,
        verification='Recompile every existing authored locale against pinned source/glossary inputs and compare saved target content. This proves structural authoring coverage, not language identity, semantic quality, independent review, font/layout fit or release acceptance.',
        gameLaunched=False, gameWrites=False, texturesChanged=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    core.require(not args.output.exists(), 'Choose a new coverage receipt; retain prior versions')
    result = inventory()
    core.atomic_write(args.output, core.json_bytes(result))
    print({key: result[key] for key in ('authoredExternal', 'authoredInitial', 'requiredExternal', 'requiredInitial')})
