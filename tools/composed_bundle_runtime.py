"""Reversible preview-only application of a verified composed draft."""
from pathlib import Path
from helltaker_localization import core
from tools.compose_native_bundle import verify_bundle, DATA


class PreparedSwap:
    def __init__(self, root, backup, payload, expected):
        self.root, self.backup = Path(root), Path(backup)
        self.rows = []
        core.require(set(payload) == set(expected), 'Preview payload scope mismatch')
        for name, after in sorted(payload.items()):
            target = core.checked_path(self.root, name)
            before = target.read_bytes()
            core.require(core.sha(before) == expected[name], 'Preview baseline changed: '+name)
            self.rows.append((name, target, before, after))
        self.backup.mkdir(exist_ok=False)
        for name, target, before, after in self.rows:
            core.atomic_write(self.backup/name, before)
        self.receipt = {name: dict(beforeSha256=core.sha(before), candidateSha256=core.sha(after),
                                  restoration='pending') for name, target, before, after in self.rows}

    def apply(self, fail_after=None):
        # Recheck the entire baseline immediately before the first mutation.
        for name, target, before, after in self.rows:
            core.require(target.read_bytes() == before, 'Preview changed after preparation: '+name)
        for count, (name, target, before, after) in enumerate(self.rows, 1):
            core.atomic_write(target, after)
            if count == fail_after:
                raise RuntimeError('Injected bundle failure between writes')
        for name, target, before, after in self.rows:
            core.require(target.read_bytes() == after, 'Installed bundle differs: '+name)

    def restore(self):
        for name, target, before, after in reversed(self.rows):
            try:
                current = target.read_bytes()
                core.require(current in (before, after), 'External mutation; backup retained')
                core.atomic_write(target, before)
                core.require(target.read_bytes() == before, 'Restored payload differs')
                self.receipt[name]['restoration'] = 'passed'
            except Exception as error:
                self.receipt[name]['restoration'] = 'blocked: '+str(error)
        return all(row['restoration'] == 'passed' for row in self.receipt.values())


def prepare(bundle, runtime, backup):
    if (Path(bundle) / 'candidate.json').exists():
        from tools.dialogue_corpus_runtime import prepare as prepare_corpus
        return prepare_corpus(bundle, runtime, backup)
    game = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker')
    core.require(Path(runtime).resolve() == core.PROJECT/'build/ru-runtime', 'Only the approved preview may be changed')
    verification = verify_bundle(bundle, game)
    core.require(verification['kind'] == 'draft', 'Synthetic UI probes cannot use the Russian runtime guards')
    info = core.read_json(Path(bundle)/'bundle.json')
    baseline = core.read_json(core.PROJECT/'evidence/ru/launch-fixed.json')['payloadHashes']
    native = core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
    for name, row in native.items():
        core.require(core.sha(core.checked_path(runtime, DATA+name).read_bytes()) == row['sha256'], 'Preview native baseline changed: '+name)
    for name, digest in baseline.items():
        core.require(core.sha(core.checked_path(runtime, name).read_bytes()) == digest, 'Preview table baseline changed: '+name)
    payload = {name:core.checked_path(bundle, 'files/'+name).read_bytes() for name in info['files']}
    for name, raw in payload.items():
        core.require(core.sha(raw) == info['files'][name]['sha256'], 'Bundle changed after verification: '+name)
    expected = {name: native[name[len(DATA):]]['sha256'] if name.startswith(DATA) else baseline[name] for name in payload}
    swap = PreparedSwap(runtime, backup, payload, expected)
    return swap, verification
