"""Reuse the recorded synthetic samples at the verified opening-screen record."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import sys
import unicodedata
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--locales', nargs='+', choices=core.LOCALES)
parser.add_argument('--normalize-nfc', action='store_true')
args = parser.parse_args()
if args.output.exists():
    raise ValueError('Choose a new evidence directory')
recipe = core.PROJECT / 'tools/build_script_probes.py'
tree = ast.parse(recipe.read_text())
samples = next(ast.literal_eval(n.value) for n in tree.body
               if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'samples' for t in n.targets))
assert set(samples) == set(core.LOCALES)
source = core.validate_source(core.read_json(core.SOURCE))
key = 'local/m1.json:L0020'
rows = []
for locale, sample in samples.items():
    if args.locales and locale not in args.locales:
        continue
    logical = sample + ' — Helltaker'
    text = unicodedata.normalize('NFC', logical) if args.normalize_nfc else logical
    authored = {'locale': locale, 'sourceFingerprint': source['fingerprint'],
                'translations': {key: {'sourceSha256': source['records'][key]['sourceSha256'], 'text': text}}}
    pack = core.build_pack(source, locale, args.output / locale, authored, 'probe')
    core.verify_pack(args.output / locale)
    rows.append({'locale': locale, 'logicalSample': logical, 'sample': text, 'normalization': 'NFC' if args.normalize_nfc else 'none', 'packFingerprint': pack['fingerprint'],
                 'runtime': 'not-run', 'acceptance': 'synthetic probe only; not translated game text'})
(args.output / 'manifest.json').write_text(json.dumps({'samplesRecipeSha256': hashlib.sha256(recipe.read_bytes()).hexdigest(),
    'record': key, 'rows': rows}, ensure_ascii=False, indent=2) + '\n')
print('Built and verified', len(rows), 'opening probes')
