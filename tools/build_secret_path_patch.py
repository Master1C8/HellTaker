#!/usr/bin/env python3
"""Prepare a source-bound secret-scene path repair; never install it."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[1]
SOURCE_SHA = '19da36048bcae55786e097ad2901ed4cab1937a9268628095218bfb9733819f7'
OLD = '\\local\\9.json'
NEW = '/local/9.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patch(raw):
    if sha(raw) != SOURCE_SHA:
        raise ValueError('Original assembly fingerprint mismatch')
    old, new = OLD.encode('utf-16-le'), NEW.encode('utf-16-le')
    if len(old) != len(new) or raw.count(old) != 1:
        raise ValueError('Expected exactly one same-length shared literal')
    result = raw.replace(old, new)
    changes = [i for i, (a, b) in enumerate(zip(raw, result)) if a != b]
    if len(changes) != 2 or any(raw[i] != 92 or result[i] != 47 for i in changes):
        raise ValueError('Unexpected byte changes')
    return result, changes


def build(source, output):
    source, output = source.resolve(), output.resolve()
    if output.exists() or PROJECT / 'build' not in output.parents:
        raise ValueError('Choose a new output under canonical project build/')
    raw = source.read_bytes()
    payload, offsets = patch(raw)
    inspector = PROJECT / 'build/engine-inspector-v5/engine-inspector.dll'
    def inspect(path):
        return subprocess.check_output(['dotnet', str(inspector), str(path), ''], text=True)
    before = inspect(source)
    expected = before.replace(json.dumps(OLD), json.dumps(NEW))
    if before.count('ldstr ' + json.dumps(OLD)) != 2:
        raise ValueError('Unexpected literal consumers')
    consumers = [block.splitlines()[0] for block in before.split('METHOD ')[1:]
                 if 'ldstr ' + json.dumps(OLD) in block]
    if consumers != ['secret_V::Start', 'secret_VI::Start']:
        raise ValueError('Unexpected consumer methods')
    output.mkdir(parents=True)
    target = output / 'Assembly-CSharp.dll'
    target.write_bytes(payload)
    if inspect(target) != expected or target.read_bytes() != payload:
        raise ValueError('Reopened assembly differs from expected IL; output is unaccepted')
    if source.read_bytes() != raw:
        raise ValueError('Input changed during build')
    report = dict(schemaVersion=1, status='candidate; exact byte and IL checks passed; runtime pending',
                  sourceSha256=sha(raw), outputSha256=sha(payload),
                  recipeSha256=sha(Path(__file__).read_bytes()),
                  inspectorSha256=sha(inspector.read_bytes()), changedByteOffsets=offsets,
                  consumers=consumers, oldValue=OLD, newValue=NEW,
                  methodsChecked=before.count('METHOD '), sourceWrites=False,
                  textureWrites=False, translationChanges=False,
                  limits='Does not establish failure or correction in the shipped Unity Mono runtime.')
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.source, args.output), indent=2))
