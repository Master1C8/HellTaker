from pathlib import Path
import shutil,subprocess,unicodedata,json
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();w=core.read_json('translations/pl/wording.json');t=core.read_json('translations/pl/translation.json')
assert t==compile_wording(source,w,'pl',partial=True)
assert len(t['translations'])==343
before=json.loads(subprocess.check_output(['git','show','f225eb5:translations/pl/translation.json']))
assert len(before['translations'])==195
assert all(t['translations'][k]==v for k,v in before['translations'].items())
assert set(t['translations'])<=set(scope['included'])
assert 'local/m.json:L0031' not in t['translations']
for row in t['translations'].values():assert row['text']==unicodedata.normalize('NFC',row['text'])
reject=Path('build/pl-incomplete-pack-rejection-002');assert not reject.exists()
try:core.build_pack(source,'pl',reject,authored=t,kind='draft')
except core.LocalizationError as e:assert str(e)=='Translation must cover every visible source ID'
else:raise AssertionError('Incomplete pack accepted')
assert not reject.exists()
out=Path('evidence/pl/dialogue-preparation-002');out.mkdir(parents=True,exist_ok=False)
for name in ('author-pl-examtaker','author-pl-judgement','record-pl-special-batch'):
 shutil.copyfile('build/'+name+'.py',out/(name+'.py'))
inputs=['resources/source.json','resources/dialogue-scope.json','resources/special-scenes.json','data/games/helltaker/locales/pl.json','data/games/helltaker/review/locales/pl.json','translations/pl/wording.json','translations/pl/translation.json']
result={'locale':'pl','status':'partial special-scene wording preparation; not editor-reviewed or release-ready','sourceFingerprint':source['fingerprint'],'inputs':{p:core.sha(Path(p).read_bytes()) for p in inputs},'previousCommit':'f225eb5','previousRecordsPreserved':195,'addedRecords':148,'authoredRecordCount':343,'requiredDialogueRecordCount':len(scope['included']),'remainingIds':sorted(set(scope['included'])-set(t['translations'])),'checks':{'recompilation':'exact match','scope':'all authored IDs included; no protected or excluded IDs','textContract':'all authored rows validate against source and protected display values; NFC confirmed','incompletePack':'rejected for missing visible coverage before output creation'},'decisions':{'examtaker':'Preserve anonymous speaker labels until the reveal, Obiekt 66/6th batch/three sixes/Obiekt 67 correction and Obiekt nie-66; Lucy addresses Loremaster politely as pani. Female scientists use feminine plural; Obiekt 67 masculine singular.','judgement':'Preserve uppercase threats, softened speech after compliments, all choice order and repeated silences. Nekropolia remains a faction; feminine inflection applies to the High Prosecutor.','ordinaryRow':'Thanks row remains withheld until the special-scene preparation gate.'},'next':['Prepare remaining endings, epilogue, narration and ritual dialogue.','Complete special-scene author review and technical contracts.','Complete whole-corpus semantic audit, corrections, independent review and native/platform acceptance.'],'independentReview':'not performed','runtimeAcceptance':'not performed'}
core.atomic_write(out/'checkpoint.json',core.json_bytes(result));print('343 records validated; 148 added, previous 195 unchanged; 173 remain.')
