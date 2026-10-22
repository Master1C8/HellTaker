"""Test row preservation using shipped Mono; does not certify Unity line breaking."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tools.run_mono_path_probe import PROJECT, sha
from helltaker_localization.core import split_table, join_table

SEPARATORS = {'plain': ' ', 'lf': '\n', 'cr': '\r', 'crlf': '\r\n',
              'nel': '\u0085', 'ls': '\u2028', 'ps': '\u2029', 'vt': '\v', 'ff': '\f'}


def run(game, compiler, output):
    game, compiler, output = game.resolve(), compiler.resolve(), output.resolve()
    if output.exists() or PROJECT / 'build' not in output.parents or game in output.parents:
        raise ValueError('Choose a new output under build/, outside game data')
    app = game / 'helltaker_osx.app'
    library = app / 'Contents/Frameworks/MonoBleedingEdge/MonoEmbedRuntime/osx/libmonobdwgc-2.0.dylib'
    managed = app / 'Contents/Resources/Data/Managed'
    config = app / 'Contents/MonoBleedingEdge/etc/mono/config'
    native = PROJECT / 'tools/mono_file_path_probe.c'
    source = PROJECT / 'tools/mono_table_separator_probe.cs'
    inputs = {str(p): sha(p) for p in (library, managed / 'mscorlib.dll', config, compiler, native, source, Path(__file__))}
    output.mkdir(parents=True)
    expected = []
    fixtures = {}
    for name, separator in SEPARATORS.items():
        path = output / (name + '.txt')
        payload = b'\xff\xfe' + ('HEAD\r\nA' + separator + 'B\r\nTAIL\r\n').encode('utf-16-le')
        path.write_bytes(payload)
        fixtures[name] = sha(path)
        rows = ['HEAD', 'A', 'B', 'TAIL'] if name in ('lf', 'cr', 'crlf') else ['HEAD', 'A' + separator + 'B', 'TAIL']
        parsed = split_table(payload)
        if [row for row, ending in parsed] != rows or join_table(parsed) != payload:
            raise ValueError('Packager row/byte mismatch: ' + name)
        expected.append(name + ':' + str(len(rows)) + ':' + ':'.join(''.join(f'{ord(c):04X}' for c in row) for row in rows))
    commands = [
        ['clang', '-arch', 'x86_64', '-Wall', '-Wextra', '-Werror', str(native), '-o', str(output / 'probe')],
        ['dotnet', str(compiler), '-nologo', '-noconfig', '-nostdlib', '-target:exe',
         '-reference:' + str(managed / 'mscorlib.dll'), '-out:' + str(output / 'probe.exe'), str(source)],
    ]
    for command in commands:
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=60)
    command = [str(output / 'probe'), str(library), str(managed), str(config), str(output / 'probe.exe'), str(output)]
    env = os.environ.copy()
    env.pop('MONO_IOMAP', None)
    result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
    (output / 'stdout.txt').write_text(result.stdout)
    (output / 'stderr.txt').write_text(result.stderr)
    if result.returncode != 0 or result.stdout.splitlines() != expected:
        raise ValueError('Unexpected Mono row boundary; inspect retained stdout/stderr')
    for path, digest in inputs.items():
        if sha(Path(path)) != digest:
            raise ValueError('Input changed during probe: ' + path)
    for name, digest in fixtures.items():
        if sha(output / (name + '.txt')) != digest:
            raise ValueError('Fixture changed during probe: ' + name)
    report = {'status': 'shipped Mono row preservation verified; Unity rendering unverified',
              'inputs': inputs, 'fixtures': fixtures, 'compilationCommands': commands, 'probeCommand': command,
              'exitCode': result.returncode, 'actual': result.stdout.splitlines(),
              'executableSha256': sha(output / 'probe'), 'managedProbeSha256': sha(output / 'probe.exe'),
              'gameWrites': False, 'packagerExactByteRoundtrip': True, 'limits': [
                  'LF, CR and CRLF split the fixture into four rows; unsuitable for within-record wrapping.',
                  'NEL, LS, PS, VT and FF preserve all three rows and their exact UTF-16 content.',
                  'Preserving a separator does not prove Unity renders it as a line break.',
                  'No separator is approved for production output by this probe.']}
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--compiler', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = run(args.game, args.compiler, args.output)
    print(json.dumps({'status': report['status'], 'actual': report['actual']}, indent=2))
