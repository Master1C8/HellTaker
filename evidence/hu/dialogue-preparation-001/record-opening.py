from pathlib import Path
import shutil
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();w=core.read_json('translations/hu/wording.json');t=core.read_json('translations/hu/translation.json')
assert t==compile_wording(source,w,'hu',partial=True)
assert len(t['translations'])==195
assert set(t['translations'])<=set(scope['included'])
assert 'local/m.json:L0031' not in t['translations']
reject=Path('build/hu-incomplete-pack-rejection-001');assert not reject.exists()
try:core.build_pack(source,'hu',reject,authored=t,kind='draft')
except core.LocalizationError as e:
 assert str(e)=='Translation must cover every visible source ID'
else:raise AssertionError('Incomplete pack accepted')
assert not reject.exists()
out=Path('evidence/hu/dialogue-preparation-001');out.mkdir(parents=True,exist_ok=False)
shutil.copyfile('build/author-hu-opening.py',out/'author-opening.py')
shutil.copyfile('build/record-hu-opening.py',out/'record-opening.py')
inputs=['resources/source.json','resources/dialogue-scope.json','resources/special-scenes.json','data/games/helltaker/locales/hu.json','data/games/helltaker/review/locales/hu.json','translations/hu/wording.json','translations/hu/translation.json']
review={'locale':'hu','status':'partial special-scene wording preparation; not editor-reviewed or release-ready','sourceFingerprint':source['fingerprint'],'inputs':{p:core.sha(Path(p).read_bytes()) for p in inputs},'authoredRecordCount':195,'requiredDialogueRecordCount':len(scope['included']),'remainingIds':sorted(set(scope['included'])-set(t['translations'])),'checks':{'recompilation':'exact match','scope':'all authored IDs included; no protected or excluded IDs','textContract':'all authored rows validate against source and protected display values','incompletePack':'rejected for exact missing-visible-coverage reason before output creation'},'decisions':{'address':'Pandemonica uses professional third-person polite address. Other recruitment dialogue and the narrator use familiar singular address. Hungarian pronouns are gender-neutral; character identities remain those in the approved glossary.','gender':'Female speakers, male protagonist and collective Cerberus follow the approved identities; Hungarian does not add grammatical gender to neutral pronouns.','wordplay':'Malina: Mire megy ki a játék? / Veled szívesen játszanék. Retains suspicion, flirtation and gaming resolution.','branches':'Recruitment choices, death outcomes, heaven diversion and fictional spike-death choices retain original order.','scope':'Headers are prepared across the corpus; body text currently covers chapters I–VIII and hints I–VII. Ordinary thanks row withheld until the special-scene gate.'},'next':['Prepare remaining special-scene target wording, including Examtaker, Judgement and endings.','Complete special-scene author review and technical contracts before ordinary thanks row.','Complete full semantic audit, correction closure and independent review.','Build corpus-bound renderer resources and verify native/platform behavior.'],'independentReview':'not performed','runtimeAcceptance':'not performed'}
core.atomic_write(out/'checkpoint.json',core.json_bytes(review));print('195 authored records verified; 321 remaining; incomplete build correctly rejected.')
