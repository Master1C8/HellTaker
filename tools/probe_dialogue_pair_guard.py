"""Guard an appended-row opening by its reviewed frame and all native inputs."""
from PIL import Image
from helltaker_localization import core
from tools.probe_opening_guard import compare

REGISTRY = core.PROJECT / 'resources/dialogue-pair-guards.json'
DATA = 'helltaker_osx.app/Contents/Resources/Data/'


def binding(key, verification):
    rows = core.read_json(REGISTRY)
    core.require(key in rows, 'Unknown dialogue pair guard')
    row = rows[key]
    core.require(row['status'] == 'visually-reviewed' and row['stateKey'] == 'opening-prompt', 'Pair guard not reviewed')
    core.require(verification['scene'] == 'level0' and verification['table'] == 'local/m1.json', 'Wrong pair route')
    core.require(verification['compiledSceneSha256'] == row['sceneSha256']
                 and verification['compiledTableSha256'] == row['tableSha256'], 'Pair guard payload changed')
    reference = core.checked_path(core.PROJECT, row['referenceFrame'])
    core.require(core.sha(reference.read_bytes()) == row['referenceSha256'], 'Reviewed pair frame changed')
    return row


def inspect(frame, pid, row, runtime):
    for path, key in [('local/m1.json', 'tableSha256'), (DATA + 'level0', 'sceneSha256'),
                      (DATA + 'sharedassets0.assets', 'fontAssetSha256')]:
        core.require(core.sha(core.checked_path(runtime, path).read_bytes()) == row[key], 'Installed pair input changed: ' + path)
    reference = core.checked_path(core.PROJECT, row['referenceFrame'])
    core.require(core.sha(reference.read_bytes()) == row['referenceSha256'], 'Reviewed pair frame changed')
    with Image.open(frame) as actual, Image.open(reference) as expected:
        errors = [compare(actual, expected, tuple(crop)) for crop in row['crops']]
    return {'status': 'passed', 'pid': pid, 'stateKey': 'opening-prompt',
            'sceneSha256': row['sceneSha256'], 'tableSha256': row['tableSha256'],
            'referenceSha256': row['referenceSha256'], 'frameSha256': core.sha(frame.read_bytes()),
            'cropErrors': errors, 'action': 'One Return; next state requires review'}
