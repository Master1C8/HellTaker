"""Revalidate the authored static source acceptance; never grant locale acceptance."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.assemble_source_inventory import assemble
from tools.build_special_scene_registry import verify as verify_registry
from tools.review_scene_consumers import build as review_consumers


def verify_bindings(receipt):
    core.require(receipt['status']=='passed-static-source-scope','Static source handoff not accepted')
    for name,digest in receipt['evidenceSha256'].items():
        core.require(core.sha(core.checked_path(core.PROJECT,name).read_bytes())==digest,
                     'Source handoff dependency changed: '+name)


def verify(game):
    receipt=core.read_json(core.PROJECT/'resources/source-handoff.json')
    verify_bindings(receipt)
    inventory=assemble(Path(game).resolve())
    core.require(core.json_bytes(inventory)==(core.PROJECT/'resources/localization-inventory.json').read_bytes(),
                 'Installed source/inventory mismatch')
    registry=verify_registry(core.read_json(core.PROJECT/'resources/special-scenes.json'))
    consumers=review_consumers()
    core.require(consumers==core.read_json(core.PROJECT/'evidence/scene-consumer-review-01.json'),
                 'Source consumer review changed')
    audio=core.read_json(core.PROJECT/'evidence/audio-source-contract-01.json')
    actual=dict(externalTables=len(core.read_json(core.SOURCE)['files']),
                externalVisibleIds=inventory['counts']['external-visible'],externalProtectedIds=inventory['counts']['external-preserve'],
                initialDisplayOccurrences=inventory['counts']['initial-visible'],initialProtectedOccurrences=inventory['counts']['initial-preserve'],
                managedLiteralOccurrences=inventory['counts']['managed-preserve'],customProtectedStrings=inventory['counts']['custom-string-preserve'],
                dialogueComponents=len(consumers['components']),dialogueNodes=sum(len(c['nodes']) for c in consumers['components'].values()),
                choiceOptionsReviewed=len(consumers['choiceOptions']),specialSceneGroups=registry['cases'],
                audioClips=len(audio['clips']),audioSources=len(audio['audioSources']),customAudioReferences=len(audio['customClipReferences']),
                textureObjectsPreserved=len(inventory['texturePreservation']['objects']))
    core.require(actual==receipt['coverage'],'Source handoff coverage mismatch')
    return dict(status='static-source-handoff-verified',receiptSha256=core.sha(core.json_bytes(receipt)),
                coverage=actual,translationEntry=receipt['translationEntry'],runtimeAcceptance=False,gameWrites=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game-root',type=Path,required=True);a=p.parse_args()
    print(json.dumps(verify(a.game_root),indent=2))
