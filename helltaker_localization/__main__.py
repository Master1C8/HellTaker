import argparse
import json
import sys
from pathlib import Path

from . import core


def main(argv=None):
    parser = argparse.ArgumentParser(description='Helltaker offline localization adapter')
    commands = parser.add_subparsers(dest='command', required=True)
    extract = commands.add_parser('extract', help='Read pinned original tables; write stable-ID source inventory')
    extract.add_argument('--game-root', required=True)
    extract.add_argument('--output', default=str(core.SOURCE))
    tmpl = commands.add_parser('template', help='Create an authoring template; this is not a translated pack')
    tmpl.add_argument('--source', default=str(core.SOURCE))
    tmpl.add_argument('--locale', required=True, choices=core.LOCALES[1:])
    tmpl.add_argument('--output', required=True)
    build = commands.add_parser('build', help='Build line-safe UTF-16 resources')
    build.add_argument('--source', default=str(core.SOURCE))
    build.add_argument('--locale', required=True, choices=core.LOCALES)
    build.add_argument('--kind', choices=('identity', 'probe', 'draft', 'translation'), default='translation')
    build.add_argument('--input')
    build.add_argument('--output', required=True)
    verify = commands.add_parser('verify', help='Verify every packed file and protected value')
    verify.add_argument('pack')
    install = commands.add_parser('select', help='Select a pack, backing up originals; close the game first')
    install.add_argument('--game-root', required=True)
    install.add_argument('--pack', required=True)
    install.add_argument('--allow-probe', action='store_true', help='Explicitly allow a synthetic lab pack')
    for name in ('restore', 'recover', 'status'):
        command = commands.add_parser(name)
        command.add_argument('--game-root', required=True)
    commands.add_parser('locales', help='Show exact supported configuration codes')
    args = parser.parse_args(argv)
    try:
        if args.command == 'extract':
            value = core.inspect_source(args.game_root)
            output = Path(args.output)
            core.require(not output.exists(), 'Source export exists; do not overwrite a pinned inventory')
            core.atomic_write(output, core.json_bytes(value))
            value = {'files': len(value['files']), 'records': len(value['records']),
                     'fingerprint': value['fingerprint'], 'output': str(output.absolute())}
        elif args.command == 'template':
            value = core.template(core.read_json(args.source), args.locale)
            core.require(not Path(args.output).exists(), 'Authoring output already exists')
            core.atomic_write(args.output, core.json_bytes(value))
            value = {'locale': args.locale, 'status': 'template-not-translated', 'output': args.output}
        elif args.command == 'build':
            value = core.build_pack(core.read_json(args.source), args.locale, args.output,
                                    core.read_json(args.input) if args.input else None, args.kind)
            value = {'locale': value['locale'], 'kind': value['kind'], 'files': len(value['files']),
                     'fingerprint': value['fingerprint'], 'rendering': value['rendering']}
        elif args.command == 'verify':
            info = core.verify_pack(args.pack)
            value = {'status': 'passed', 'locale': info['locale'], 'kind': info['kind'],
                     'files': len(info['files']), 'rendering': info['rendering']}
        elif args.command == 'select':
            value = core.install(args.game_root, args.pack, args.allow_probe)
        elif args.command == 'locales':
            value = list(core.LOCALES)
        else:
            value = getattr(core, args.command)(args.game_root)
        print(json.dumps(value, ensure_ascii=False, indent=2))
        return 0
    except (core.LocalizationError, OSError, ValueError, KeyError, TypeError) as error:
        print(f'Localization error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
