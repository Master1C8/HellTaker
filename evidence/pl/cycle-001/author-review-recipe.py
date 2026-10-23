from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.build_dialogue_scope import load_scope,scope_translation
from tools.build_dialogue_audit_closure import build
P=core.PROJECT;T=P/'translations/pl';C=P/'evidence/pl/cycle-001';C.mkdir(exist_ok=False)
read=core.read_json
write=lambda p,d:core.atomic_write(p,core.json_bytes(d))
hashfile=lambda p:core.sha(Path(p).read_bytes())
source,scope=load_scope();old=read(T/'translation.json');w=read(T/'wording.json');dec=read(T/'dialogue-decisions.json')
assert len(old['translations'])==515
rows=[{'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':v['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']} for k,v in old['translations'].items()]
write(C/'special-before-rows.json',rows)
changes=[
('local/10_az.json:L0011','A moje badania ledwie musnęły powierzchnię. Chcesz dziś dołączyć do moich badań?','Use badania for the ongoing research invitation; studia misleadingly suggested joining a degree course.'),
('local/10_ed.json:L0011','Opowiedziana ci przez starą, dobrą Beelzebub.','Keep the narrator addressing one listener consistently with surrounding ty/ci and the uncertain Helltaker identity.'),
('local/11_1.json:L0036','Opowiedziana ci przez starą, dobrą Beelzebub.','Repair the repeated narrator line to the same singular addressee, including the secret-ending identity questions.'),
('local/10_lu.json:L0006','Nie ma o czym mówić. To najmniej, co mogę zrobić.','Restore least I can do; Tyle mogę zrobić could imply this is all she can do.'),
('local/11_1.json:L0004','Raczej je czujesz, niż widzisz. Samo pojęcie wzroku już nie istnieje.','Restore disappearance of the concept of sight, rather than merely saying sight no longer matters.'),
('local/11_1.json:L0006','Ale nie umierasz. Samo pojęcie śmierci też już nie istnieje.','Restore the matching disappearance of the concept of death and retain the explicit inability to die.'),
('localHM/hm_0.json:L0004','Pewnego dnia bohater budzi się z marzeniem.','Restore the opening dream callback to local/m1 L12 and the following nightmare reversal; ze snu instead meant waking from sleep.')]



findings=[]
for k,after,reason in changes:
 findings.append({'id':k,'before':old['translations'][k]['text'],'after':after,'reason':reason})
 r=source['records'][k];w['files'][r['path']][str(r['line'])]=after
# Validate the complete proposed correction batch before committing authored output.
special=compile_wording(source,w,'pl',partial=True);assert set(special['translations'])==set(old['translations'])
assert {k for k in old['translations'] if old['translations'][k]['text']!=special['translations'][k]['text']}=={k for k,_,_ in changes}
write(T/'wording.json',w);write(T/'translation.json',special)
for case in dec['cases'].values():
 case['status']='author semantic review passed; independent and runtime acceptance pending'
 case['targetBindings']={k:core.sha(special['translations'][k]['text'].encode()) for k in case['targetBindings']}
assert set().union(*(set(c['targetBindings']) for c in dec['cases'].values()))==set(special['translations'])
dec['status']='author pretranslation gate passed; independent review pending';dec['pretranslationGate']='passed-author-review';dec['pending']=['Independent diff review','Corpus resources, installation and native/platform acceptance','Final packaging'];dec['inputs']['translations/pl/translation.json']=hashfile(T/'translation.json')
write(C/'special-gate-target.json',special);write(C/'special-gate-decisions.json',dec);write(C/'correction-delta.json',findings)
write(C/'special-gate-proof.json',{'locale':'pl','status':'passed-author-pretranslation-gate; not independent or runtime acceptance','records':515,'review':'All 515 source/target pairs read in two complete bounded batches (260 and 255). All 14 special-scene decisions checked against target context. Seven corrections restore research wording, singular narrator address, least-I-can-do meaning, Abyss concepts and the opening dream callback. All choice identities and original outcome logic retained.','snapshotTargetSha256':hashfile(C/'special-gate-target.json'),'snapshotDecisionsSha256':hashfile(C/'special-gate-decisions.json'),'ordinaryRowAbsent':'local/m.json:L0031','correctionDelta':'evidence/pl/cycle-001/correction-delta.json','limits':['Original-font character coverage only; full layout and native acceptance pending.','Independent review pending.']})
# Ordinary row is authored only after the special-scene gate snapshot.
w['files']['local/m.json']['31']='Dzięki za grę!'
final=compile_wording(source,w,'pl',partial=True);assert len(final['translations'])==516
final['scope']='All 516 dialogue-scope records; menus and settings excluded. Author semantic pass complete; independent review pending.'
write(T/'wording.json',w);write(T/'translation.json',final)
dec['inputs']['translations/pl/translation.json']=hashfile(T/'translation.json');dec['pretranslationEvidence']='evidence/pl/cycle-001/special-gate-proof.json';write(T/'dialogue-decisions.json',dec)
k='local/m.json:L0031';rows.append({'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':final['translations'][k]['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']});order={k:i for i,k in enumerate(source['records'])};rows.sort(key=lambda r:order[r['id']]);write(C/'before-review-rows.json',rows)
contexts=[k for k in final['translations'] if k.startswith(('local/10_az.json:','local/10_ed.json:','local/11_1.json:','local/10_lu.json:','local/m1.json:','localHM/hm_0.json:'))]
write(C/'findings.json',{'locale':'pl','reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'findings':findings,'conceptContextIds':contexts});closure=build(C,'pl',C/'closure')
scoped=scope_translation(source,scope,final);write(T/'dialogue-translation.json',scoped);pack=P/'build/pl-dialogue-draft-001';assert not pack.exists();info=core.build_pack(source,'pl',pack,scoped,kind='draft');core.verify_pack(pack)
physical={}
for name in source['files']:
 for i,(text,ending) in enumerate(core.split_table((pack/'files'/name).read_bytes()),1):physical[f'{name}:L{i:04d}']=(text,ending)
excluded=[k for k in source['records'] if k not in scope['included']];assert len(excluded)==70
for k in excluded:assert physical[k]==(source['records'][k]['text'],source['records'][k]['ending'])
for k,r in source['records'].items():assert physical[k][1]==r['ending']
for k,v in final['translations'].items():assert physical[k][0]==v['text']
write(C/'semantic-review.json',{'locale':'pl','status':'author semantic pass complete; independent review pending','reviewedIds':[r['id'] for r in rows],'reviewedCount':516,'reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'finalTranslationSha256':hashfile(T/'translation.json'),'corrections':7,'reviewedFields':['Source fidelity, information order and modality','Speakers, actors, addressees and grammatical gender','Approved terminology and Polish ty/pan/pani and collective feminine agreement','Jokes, threats, profanity and callbacks','Choice identity and unchanged original outcome logic','Native multi-row and cross-node sentence continuation'],'ordinaryRowReview':'Thanks for playing! → Dzięki za grę!, authored after the saved 515-record gate.','independentReview':'pending; this is an author review only','independentClosure':'evidence/pl/cycle-001/closure/manifest.json','closureCount':closure['closure'],'draft':'build/pl-dialogue-draft-001','limits':['Corpus layout/native resources not built yet','Independent review, platform acceptance and final release packaging pending']})
write(C/'validation.json',{'locale':'pl','status':'passed static draft validation; not release acceptance','packFingerprint':info['fingerprint'],'files':47,'authoredRowsMatched':516,'excludedAndProtectedRowsUnchanged':70,'physicalLineEndingsUnchanged':len(physical),'correctionBatch':'All seven proposed target changes compile together; unchanged target rows preserved exactly.','pending':['Corpus layout and native resources','Independent review','Installation/restoration','Native dialogue/platform acceptance','Final packaging']})
print({'records':516,'corrections':7,'closure':closure,'packFingerprint':info['fingerprint'],'preservedRows':70})
