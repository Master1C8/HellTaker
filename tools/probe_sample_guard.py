"""Match reviewed font samples only with their exact pack and native font asset."""
from PIL import Image
from helltaker_localization import core
from tools.probe_opening_guard import compare

REGISTRY=core.PROJECT/'resources/renderer-sample-guards.json'


def binding(locale, pack, font_patch, state='sample-dialogue'):
    core.require(state in ('sample-dialogue','opening-prompt'),'Unsupported bound probe state')
    samples=core.read_json(REGISTRY)['openings' if state=='opening-prompt' else 'samples']
    core.require(locale in samples,'Unknown sample guard locale')
    row=samples[locale]
    core.require(row['status']=='visually-reviewed','Sample not visually reviewed')
    core.require(row.get('stateKey','sample-dialogue')==state,'Bound probe state mismatch')
    core.verify_pack(pack)
    # verify_pack validates the payload; read the versioned manifest for binding.
    info=core.read_json(pack/'pack.json')
    patch=core.read_json(font_patch/'patch.json')
    core.require(info['locale']==row['locale'] and info['kind']=='probe','Wrong sample locale or pack kind')
    core.require(info['fingerprint']==row['packFingerprint'],'Sample pack changed')
    core.require(patch['patchSha256']==row['fontPatchSha256'] and
                 core.sha((font_patch/'sharedassets0.assets').read_bytes())==row['fontPatchSha256'],'Sample font changed')
    path=core.checked_path(core.PROJECT,row['referenceFrame'])
    core.require(core.sha(path.read_bytes())==row['referenceSha256'],'Reviewed sample frame changed')
    return row


def inspect(frame_path, pid, row, runtime):
    core.require(core.sha((runtime/'local/m1.json').read_bytes())==row['m1Sha256'],'Installed sample text changed')
    core.require(core.sha((runtime/'helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets').read_bytes())==row['fontPatchSha256'],'Installed sample font changed')
    reference=core.checked_path(core.PROJECT,row['referenceFrame'])
    core.require(core.sha(reference.read_bytes())==row['referenceSha256'],'Reviewed sample frame changed')
    with Image.open(frame_path) as frame,Image.open(reference) as expected:
        errors=[compare(frame,expected,tuple(crop)) for crop in row['crops']]
    state=row.get('stateKey','sample-dialogue')
    core.require(state in ('sample-dialogue','opening-prompt'),'Unsupported bound probe state')
    return dict(status='passed',pid=pid,stateKey=state,locale=row['locale'],
                packFingerprint=row['packFingerprint'],fontPatchSha256=row['fontPatchSha256'],
                referenceSha256=row['referenceSha256'],frameSha256=core.sha(frame_path.read_bytes()),
                cropErrors=errors,action='One Return; next-state verification required')
