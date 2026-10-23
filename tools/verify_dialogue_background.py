"""Rebuild existing dialogue candidates and verify baselines without launching Unity."""
import argparse
from pathlib import Path
from helltaker_localization import core
from tools.build_shaped_carrier_probe import create


def verify(output):
    output = Path(output).resolve()
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents,
                 'Choose a new project build directory')
    game = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker')
    preview = core.PROJECT / 'build/ru-runtime'
    native = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    source = core.validate_source(core.read_json(core.SOURCE))
    preview_tables = core.read_json(core.PROJECT / 'evidence/ru/launch-fixed.json')['payloadHashes']

    def baselines():
        for root in (game, preview):
            for name, row in native.items():
                path = root / 'helltaker_osx.app/Contents/Resources/Data' / name
                core.require(core.sha(path.read_bytes()) == row['sha256'], 'Native baseline changed: ' + str(path))
        for name, row in source['files'].items():
            core.require(core.sha((game / name).read_bytes()) == row['sha256'], 'Original table changed: ' + name)
        for name, digest in preview_tables.items():
            core.require(core.sha((preview / name).read_bytes()) == digest, 'Preview table changed: ' + name)
        return dict(nativeFilesPerInstallation=len(native), originalTables=len(source['files']),
                    previewTables=len(preview_tables), status='passed')

    before = baselines()
    rows = {}
    for locale in ('ar', 'fa', 'he', 'hi', 'th'):
        report = create(locale, output / locale, opening=True)
        plan = core.read_json(output / locale / 'plan/review.json')
        remap = plan['remaps'][0]
        core.require(remap['nodeId'] == 'level0:414:dialogueArray[8]' and
                     remap['expectedIndices'] == [19, 20] and len(remap['encodedLines']) == 2,
                     'Direct dialogue entry does not preserve the two-slot contract')
        previous = core.PROJECT / 'build/shaped-entry-01' / locale / 'candidate'
        comparisons = {}
        if previous.exists():
            # The trigger-entry repair changes only the scene remap; font and
            # carrier bytes must retain the existing candidate exactly.
            for name in ('local/m1.json', 'sharedassets0.assets'):
                same = (previous / name).read_bytes() == (output / locale / 'candidate' / name).read_bytes()
                core.require(same, 'Existing candidate changed: ' + locale + '/' + name)
                comparisons[name] = 'byte-identical'
        rows[locale] = dict(candidate=str((output / locale / 'candidate').relative_to(core.PROJECT)),
            sceneSha256=report['compiledSceneSha256'], tableSha256=report['compiledTableSha256'],
            fontAssetSha256=report['fontAsset']['sha256'], previousCandidate=comparisons,
            effectiveSize=next(iter(plan['layouts'].values()))['budget']['font_size_px'],
            runtime='not-run; explicit foreground authorization required')
    result = dict(status='passed-static-dialogue-closeout', scope='Existing five synthetic dialogue candidates only',
                  locales=rows, before=before, after=baselines(), gameLaunched=False,
                  recipes={str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in
                           [Path(__file__).resolve(), core.PROJECT/'tools/build_shaped_carrier_probe.py',
                            core.PROJECT/'helltaker_localization/display_compiler.py',
                            core.PROJECT/'tools/build_dialogue_scene_plan.py']})
    (output / 'verification.json').write_bytes(core.json_bytes(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    print(core.json_bytes(verify(parser.parse_args().output)).decode())
