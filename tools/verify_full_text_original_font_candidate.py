"""Rebuild a full-text candidate from pinned inputs and compare delivered bytes."""
import argparse
from pathlib import Path
import tempfile

from helltaker_localization import core
from tools.build_full_text_original_font_candidate import build


def compare(candidate, rebuilt):
    actual = {p.relative_to(candidate).as_posix() for p in candidate.rglob('*') if p.is_file()}
    expected = {p.relative_to(rebuilt).as_posix() for p in rebuilt.rglob('*') if p.is_file()}
    core.require(actual == expected, 'Candidate file inventory differs from verified rebuild')
    for name in sorted(expected):
        core.require((candidate / name).read_bytes() == (rebuilt / name).read_bytes(),
                     'Candidate payload/report differs from verified rebuild: ' + name)


def verify(candidate, data_root, layout, pack):
    with tempfile.TemporaryDirectory(prefix='full-text-rebuild-', dir=core.PROJECT / 'build') as directory:
        rebuilt = Path(directory) / 'candidate'
        counts = build(data_root, layout, pack, rebuilt)
        compare(candidate.resolve(), rebuilt)
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('candidate', 'data-root', 'layout', 'pack'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    print(verify(args.candidate, args.data_root, args.layout, args.pack))
