from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.build_dialogue_scope import load_scope,scope_translation
from tools.build_dialogue_audit_closure import build
P=core.PROJECT;T=P/'translations/ro';C=P/'evidence/ro/cycle-001';C.mkdir(exist_ok=False)
read=core.read_json
write=lambda p,d:core.atomic_write(p,core.json_bytes(d))
hashfile=lambda p:core.sha(Path(p).read_bytes())
source,scope=load_scope();old=read(T/'translation.json');w=read(T/'wording.json');dec=read(T/'dialogue-decisions.json')
assert len(old['translations'])==515
rows=[{'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':v['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']} for k,v in old['translations'].items()]
write(C/'special-before-rows.json',rows)
changes=[('local/4.json:L0003', 'Ce joc încerci să joci?', 'Replace the unnatural Ce jocuri faci with a suspicious game idiom; preserve the bridge to the flirtatious play-with-you response.'), ('local/5h.json:L0003', 'Ce? N-ai mai jucat vreun joc de explorat temnițe bazat pe ritm?', 'Restore the reference to a rhythm-based dungeon-crawler game genre, rather than implying physically playing in dungeons.'), ('local/9h.json:L0003', 'Dacă nu reușești, poți sări peste partea asta din meniul de pauză. N-am chef să stau aici toată ziua.', 'Give sari peste its required object while retaining the menu-skipping instruction and impatience.'), ('localHM/hm_6.json:L0010', 'Iar despre calitatea clătitelor ei aș putea vorbi la nesfârșit.', 'Replace the literal and unnatural nu mă pornești despre calitatea with the Romanian expression for endless praise.')]



findings=[]
for k,after,reason in changes:
 findings.append({'id':k,'before':old['translations'][k]['text'],'after':after,'reason':reason})
 r=source['records'][k];w['files'][r['path']][str(r['line'])]=after
# Validate the complete proposed correction batch before committing authored output.
special=compile_wording(source,w,'ro',partial=True);assert set(special['translations'])==set(old['translations'])
assert {k for k in old['translations'] if old['translations'][k]['text']!=special['translations'][k]['text']}=={k for k,_,_ in changes}
write(T/'wording.json',w);write(T/'translation.json',special)
for case in dec['cases'].values():
 case['status']='author semantic review passed; independent and runtime acceptance pending'
 case['targetBindings']={k:core.sha(special['translations'][k]['text'].encode()) for k in case['targetBindings']}
assert set().union(*(set(c['targetBindings']) for c in dec['cases'].values()))==set(special['translations'])
dec['status']='author pretranslation gate passed; independent review pending';dec['pretranslationGate']='passed-author-review';dec['pending']=['Independent diff review','Corpus resources, installation and native/roatform acceptance','Final packaging'];dec['inputs']['translations/ro/translation.json']=hashfile(T/'translation.json')
write(C/'special-gate-target.json',special);write(C/'special-gate-decisions.json',dec);write(C/'correction-delta.json',findings)
write(C/'special-gate-proof.json',{'locale':'ro','status':'passed-author-pretranslation-gate; not independent or runtime acceptance','records':515,'review':'All 515 source/target pairs read in two complete bounded batches (260 and 255). All 14 case decisions checked against target context. Four consolidated corrections repair the game idiom, rhythm-game genre reference, skipping syntax and pancake-praise idiom. Original choice identities and outcome logic retained.','snapshotTargetSha256':hashfile(C/'special-gate-target.json'),'snapshotDecisionsSha256':hashfile(C/'special-gate-decisions.json'),'ordinaryRowAbsent':'local/m.json:L0031','correctionDelta':'evidence/ro/cycle-001/correction-delta.json','limits':['Original-font character coverage only; full layout and native acceptance pending.','Independent review pending.']})
# Ordinary row is authored only after the special-scene gate snapshot.
w['files']['local/m.json']['31']='Mulțumim că ai jucat!'
final=compile_wording(source,w,'ro',partial=True);assert len(final['translations'])==516
final['scope']='All 516 dialogue-scope records; menus and settings excluded. Author semantic pass complete; independent review pending.'
write(T/'wording.json',w);write(T/'translation.json',final)
dec['inputs']['translations/ro/translation.json']=hashfile(T/'translation.json');dec['pretranslationEvidence']='evidence/ro/cycle-001/special-gate-proof.json';write(T/'dialogue-decisions.json',dec)
k='local/m.json:L0031';rows.append({'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':final['translations'][k]['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']});order={k:i for i,k in enumerate(source['records'])};rows.sort(key=lambda r:order[r['id']]);write(C/'before-review-rows.json',rows)
contexts=[k for k in final['translations'] if k.startswith(('local/4.json:','local/5h.json:','local/9h.json:','local/7.json:','localHM/hm_5.json:','localHM/hm_6.json:','local/10_lu.json:'))]
write(C/'findings.json',{'locale':'ro','reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'findings':findings,'conceptContextIds':contexts});closure=build(C,'ro',C/'closure')
scoped=scope_translation(source,scope,final);write(T/'dialogue-translation.json',scoped);pack=P/'build/ro-dialogue-draft-001';assert not pack.exists();info=core.build_pack(source,'ro',pack,scoped,kind='draft');core.verify_pack(pack)
physical={}
for name in source['files']:
 for i,(text,ending) in enumerate(core.split_table((pack/'files'/name).read_bytes()),1):physical[f'{name}:L{i:04d}']=(text,ending)
excluded=[k for k in source['records'] if k not in scope['included']];assert len(excluded)==70
for k in excluded:assert physical[k]==(source['records'][k]['text'],source['records'][k]['ending'])
for k,r in source['records'].items():assert physical[k][1]==r['ending']
for k,v in final['translations'].items():assert physical[k][0]==v['text']
write(C/'semantic-review.json',{'locale':'ro','status':'author semantic pass complete; independent review pending','reviewedIds':[r['id'] for r in rows],'reviewedCount':516,'reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'finalTranslationSha256':hashfile(T/'translation.json'),'corrections':4,'reviewedFields':['Source fidelity, information order and modality','Speakers, actors, addressees and grammatical gender','Approved terminology, Romanian familiar/polite address, masculine singular polite agreement and collective voices','Jokes, threats, profanity and callbacks','Choice identity and unchanged original outcome logic','Native multi-row and cross-node sentence continuation'],'ordinaryRowReview':'Thanks for playing! → Mulțumim că ai jucat!, authored after the saved 515-record gate.','independentReview':'pending; this is an author review only','independentClosure':'evidence/ro/cycle-001/closure/manifest.json','closureCount':closure['closure'],'draft':'build/ro-dialogue-draft-001','limits':['Corpus layout/native resources not built yet','Independent review, platform acceptance and final release packaging pending']})
write(C/'validation.json',{'locale':'ro','status':'passed static draft validation; not release acceptance','packFingerprint':info['fingerprint'],'files':47,'authoredRowsMatched':516,'excludedAndProtectedRowsUnchanged':70,'physicalLineEndingsUnchanged':len(physical),'correctionBatch':'All four proposed target changes compile together; unchanged target rows preserved exactly.','pending':['Corpus layout and native resources','Independent review','Installation/restoration','Native dialogue/roatform acceptance','Final packaging']})
print({'records':516,'corrections':4,'closure':closure,'packFingerprint':info['fingerprint'],'preservedRows':70})
