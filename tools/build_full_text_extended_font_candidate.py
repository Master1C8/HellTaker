"""Compose a full-text static candidate with verified missing-glyph extensions."""
import argparse
from pathlib import Path
import shutil
import tempfile

from helltaker_localization import core
from tools.build_full_text_original_font_candidate import build as build_text


def build(data_root, layout_path, pack_path, font_extension_path, output):
    output, layout_path, font_extension_path = output.resolve(), layout_path.resolve(), font_extension_path.resolve()
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents, 'Choose a new project build output')
    layout, extension = core.read_json(layout_path), core.read_json(font_extension_path)
    core.require(layout['locale'] == extension['locale'] and layout['fontExtension'] ==
                 str(font_extension_path.relative_to(core.PROJECT)), 'Font extension/layout identity differs')
    core.require(layout['sourceFingerprint'] == extension['sourceFingerprint'], 'Font extension/source differs')
    for name, digest in extension['inputs'].items():
        core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Font extension input changed')
    for name, digest in extension['files'].items():
        core.require(core.sha((font_extension_path.parent / name).read_bytes()) == digest, 'Font extension payload changed')
    with tempfile.TemporaryDirectory(prefix='full-text-font-compose-', dir=core.PROJECT / 'build') as directory:
        staging = Path(directory) / 'candidate'
        build_text(data_root, layout_path, pack_path, staging)
        report = core.read_json(staging / 'candidate.json')
        asset_name = extension['asset']
        core.require(asset_name == 'sharedassets0.assets' and asset_name not in report['files'],
                     'Conflicting native font layer')
        font_payload = (font_extension_path.parent / asset_name).read_bytes()
        core.require(core.sha(font_payload) == extension['patchSha256'], 'Font native payload differs')
        core.atomic_write(staging / 'files' / asset_name, font_payload)
        report['files'][asset_name] = {'sha256': extension['patchSha256'], 'sourceSha256': extension['sourceSha256']}
        for path in (font_extension_path.parent / 'licenses').iterdir():
            core.require(path.is_file() and path.suffix == '.txt', 'Unexpected font license payload')
            core.atomic_write(staging / 'licenses' / path.name, path.read_bytes())
        for path in [font_extension_path, Path(__file__).resolve()]:
            report['inputs'][str(path.relative_to(core.PROJECT))] = core.sha(path.read_bytes())
        report.update(format='helltaker-full-text-extended-font-static-candidate',
                      status='All text and full-role font extensions statically composed; native/readability/release acceptance pending',
                      fontExtension=str(font_extension_path.relative_to(core.PROJECT)),
                      fontExtensionSha256=core.sha(font_extension_path.read_bytes()), fonts=extension['fonts'],
                      licenseFiles={p.relative_to(staging).as_posix(): core.sha(p.read_bytes())
                                    for p in (staging / 'licenses').iterdir()})
        report['counts']['fontObjectsChanged'] = len(extension['changedObjects'])
        report['limits'] = ['Original glyph outlines/metrics preserved; full-role glyph extension statically checked.',
                            *extension['limits'],
                            'No native bold, effective non-body UI budgets, readability or platform acceptance.',
                            'All original textures retained. No launch, installation or source-game writes.',
                            'Appended carrier rows preserve source-aligned authored rows; not an ordinary row-count pack.']
        core.atomic_write(staging / 'candidate.json', core.json_bytes(report))
        for name, digest in report['inputs'].items():
            core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during composition')
        # Publish the success manifest only after every delivered byte passes.
        # A failed copy may leave payload fragments, never a success receipt.
        shutil.copytree(staging, output, ignore=shutil.ignore_patterns('candidate.json'))
        for name, descriptor in report['files'].items():
            core.require(core.sha((output / 'files' / name).read_bytes()) == descriptor['sha256'], 'Delivered payload differs')
        for name, digest in report['licenseFiles'].items():
            core.require(core.sha((output / name).read_bytes()) == digest, 'Delivered license differs')
        for name, digest in report['inputs'].items():
            core.require(core.sha((core.PROJECT / name).read_bytes()) == digest, 'Input changed during delivery')
        core.atomic_write(output / 'candidate.json', core.json_bytes(report))
        core.require((output / 'candidate.json').read_bytes() == core.json_bytes(report), 'Delivered report differs')
    return report['counts']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('data-root', 'layout', 'pack', 'font-extension', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(build(args.data_root, args.layout, args.pack, args.font_extension, args.output))
