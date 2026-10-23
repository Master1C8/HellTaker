from pathlib import Path
import shutil,subprocess,unicodedata,json
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();w=core.read_json('translations/hu/wording.json');t=core.read_json('translations/hu/translation.json')
assert t==compile_wording(source,w,'hu',partial=True)
assert len(t['translations'])==515
before=json.loads(subprocess.check_output(['git','show','9b5c978:translations/hu/translation.json']))
assert len(before['translations'])==343
assert all(t['translations'][k]==v for k,v in before['translations'].items())
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
assert set(t['translations'])<=set(scope['included'])
for row in t['translations'].values():assert row['text']==unicodedata.normalize('NFC',row['text'])
reject=Path('build/hu-incomplete-pack-rejection-003');assert not reject.exists()
try:core.build_pack(source,'hu',reject,authored=t,kind='draft')
except core.LocalizationError as e:assert str(e)=='Translation must cover every visible source ID'
else:raise AssertionError('Incomplete pack accepted')
assert not reject.exists()
out=Path('evidence/hu/dialogue-preparation-003');out.mkdir(parents=True,exist_ok=False)
for name in ('author-hu-endings','record-hu-endings'):
 shutil.copyfile('build/'+name+'.py',out/(name+'.py'))
inputs=['resources/source.json','resources/dialogue-scope.json','resources/special-scenes.json','data/games/helltaker/locales/hu.json','data/games/helltaker/review/locales/hu.json','translations/hu/wording.json','translations/hu/translation.json']
result={'locale':'hu','status':'special-scene wording draft complete; author gate review pending; not release-ready','sourceFingerprint':source['fingerprint'],'inputs':{p:core.sha(Path(p).read_bytes()) for p in inputs},'previousCommit':'9b5c978','previousRecordsPreserved':343,'addedRecords':172,'authoredRecordCount':515,'requiredDialogueRecordCount':len(scope['included']),'remainingIds':['local/m.json:L0031'],'checks':{'recompilation':'exact match','scope':'all authored IDs included; no protected or excluded IDs','textContract':'all authored rows validate against source and protected display values; NFC confirmed','incompletePack':'rejected for missing visible coverage before output creation'},'decisions':{'epilogue':'Retain collective Cerberus/police, canonical female/male identities despite gender-neutral Hungarian grammar, gaming profanity and the explicit blindness reveal. Preserve the exact 5:15pm token. Domestic Pandemonica uses familiar address.','abyss':'Keep false King of Hell promise, permanent banishment warning, narrator self-insert and uncertainty about the listener identity/existence. Preserve Queen Crimson title order through A Királynő Karmazsin.','scope':'Menus, settings and textures are excluded. Ordinary thanks line remains withheld until special-scene gate review.'},'next':['Read all 515 source/target pairs for the complete semantic review; consolidate objective findings.','Review all 14 applicable special-scene decisions and bind technical contracts.','Add the ordinary thanks row after the gate, prepare immutable correction closure and independent review.','Build corpus-bound renderer resources and verify native/platform behavior.'],'independentReview':'not performed','runtimeAcceptance':'not performed'}
core.atomic_write(out/'checkpoint.json',core.json_bytes(result))
core.atomic_write(out/'draft-translation.json',core.json_bytes(t))
print('515 records validated; 172 added, previous 343 unchanged; only ordinary thanks withheld.')
