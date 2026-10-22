#!/usr/bin/env python3
"""Exercise File.ReadAllLines with the shipped Mono, without launching Unity."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(game, compiler, output):
    game, compiler, output = game.resolve(), compiler.resolve(), output.resolve()
    if output.exists() or PROJECT / 'build' not in output.parents or game in output.parents:
        raise ValueError('Choose a new output under build/, outside game data')
    app = game / 'helltaker_osx.app'
    library = app / 'Contents/Frameworks/MonoBleedingEdge/MonoEmbedRuntime/osx/libmonobdwgc-2.0.dylib'
    managed = app / 'Contents/Resources/Data/Managed'
    config = app / 'Contents/MonoBleedingEdge/etc/mono/config'
    source = PROJECT / 'resources/source.json'
    if sha(game / 'local/9.json') != json.loads(source.read_text())['files']['local/9.json']['sha256']:
        raise ValueError('Expected the original secret-scene table')
    bindings = {str(p): sha(p) for p in (library, managed / 'mscorlib.dll', config, game / 'local/9.json',
                                       compiler, PROJECT / 'tools/mono_file_path_probe.c',
                                       PROJECT / 'tools/mono_file_path_probe.cs', Path(__file__))}
    output.mkdir(parents=True)
    commands = [
        ['clang', '-arch', 'x86_64', '-Wall', '-Wextra', '-Werror',
         str(PROJECT / 'tools/mono_file_path_probe.c'), '-o', str(output / 'probe')],
        ['dotnet', str(compiler), '-nologo', '-noconfig', '-nostdlib', '-target:exe',
         '-reference:' + str(managed / 'mscorlib.dll'), '-out:' + str(output / 'probe.exe'),
         str(PROJECT / 'tools/mono_file_path_probe.cs')]]
    for command in commands:
        subprocess.run(command, check=True, capture_output=True, text=True)
    command = [str(output / 'probe'), str(library), str(managed), str(config), str(output / 'probe.exe'), str(game)]
    results = []
    for iomap in (None, 'all'):
        env = os.environ.copy()
        env.pop('MONO_IOMAP', None)
        if iomap:
            env['MONO_IOMAP'] = iomap
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
        name = 'default' if iomap is None else 'iomap-all'
        (output / (name + '.stdout.txt')).write_text(result.stdout)
        (output / (name + '.stderr.txt')).write_text(result.stderr)
        expected = ['MONO_IOMAP=' + (iomap or '<unset>'),
                    'PATH=\\local\\9.json RESULT=' + ('read ROWS=10' if iomap else 'System.IO.FileNotFoundException'),
                    'PATH=/local/9.json RESULT=read ROWS=10']
        if result.returncode != 0 or result.stdout.splitlines() != expected:
            raise ValueError('Unexpected shipped Mono result; inspect ' + name)
        results.append(dict(environment=name, exitCode=result.returncode, lines=result.stdout.splitlines(),
                            stderr=result.stderr))
    for path, digest in bindings.items():
        if sha(Path(path)) != digest:
            raise ValueError('Input changed during probe: ' + path)
    report = dict(schemaVersion=1, status='shipped Mono boundary verified; Unity scene unverified',
                  inputs=bindings, compilationCommands=commands, probeCommand=command, results=results,
                  executableSha256=sha(output / 'probe'), managedProbeSha256=sha(output / 'probe.exe'),
                  gameWrites=False, texturesChanged=False,
                  limits=['Unity startup and scene execution are not part of this probe.',
                          'MONO_IOMAP=all makes both paths work; Unity startup environment remains a separate check.',
                          'This tests File.ReadAllLines, not the complete secret-scene method or gameplay.'])
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--compiler', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = run(args.game, args.compiler, args.output)
    print(json.dumps(dict(status=report['status'], results=report['results']), indent=2))
