from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.build_dialogue_scope import load_scope,scope_translation
from tools.build_dialogue_audit_closure import build
P=core.PROJECT;T=P/'translations/cs';C=P/'evidence/cs/cycle-001';C.mkdir(exist_ok=False)
read=core.read_json
write=lambda p,d:core.atomic_write(p,core.json_bytes(d))
hashfile=lambda p:core.sha(Path(p).read_bytes())
source,scope=load_scope();old=read(T/'translation.json');w=read(T/'wording.json');dec=read(T/'dialogue-decisions.json')
assert len(old['translations'])==515
rows=[{'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':v['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']} for k,v in old['translations'].items()]
write(C/'special-before-rows.json',rows)
changes=[
('local/3.json:L0002','Jsi člověk? Opravdový člověk? Prosíme, vezmi nás s sebou.','Use plural Prosíme for the collective Cerberus voice, consistent with nás and potřebujeme.'),
('local/4h.json:L0007','Dělá drahoty, ale třeba ji prokoukneš.','Replace incomplete Dělá nedostupnou with a natural Czech hard-to-get idiom while retaining the prospect of figuring her out.'),
('local/11_1.json:L0017','Když už se odsud v dohledné době nedostaneme...','Repair the unnatural na dohlednou dobu construction; preserve confinement for the foreseeable future.'),
('local/8.json:L0008','Čeho chceš dosáhnout? Myslíš, že podrobíš démony své vůli?','Remove the redundant dative si from podrobit někoho své vůli; preserve subjugation and direction of control.'),
('local/9_4.json:L0004','Když mě trestáš ty, všechny hříchy za to stojí.','Restore natural Czech worth-it syntax and clear meaning that punishment by Judgement makes all sins worthwhile.')]



findings=[]
for k,after,reason in changes:
 findings.append({'id':k,'before':old['translations'][k]['text'],'after':after,'reason':reason})
 r=source['records'][k];w['files'][r['path']][str(r['line'])]=after
# Validate the complete proposed correction batch before committing authored output.
special=compile_wording(source,w,'cs',partial=True);assert set(special['translations'])==set(old['translations'])
assert {k for k in old['translations'] if old['translations'][k]['text']!=special['translations'][k]['text']}=={k for k,_,_ in changes}
write(T/'wording.json',w);write(T/'translation.json',special)
for case in dec['cases'].values():
 case['status']='author semantic review passed; independent and runtime acceptance pending'
 case['targetBindings']={k:core.sha(special['translations'][k]['text'].encode()) for k in case['targetBindings']}
assert set().union(*(set(c['targetBindings']) for c in dec['cases'].values()))==set(special['translations'])
dec['status']='author pretranslation gate passed; independent review pending';dec['pretranslationGate']='passed-author-review';dec['pending']=['Independent diff review','Corpus resources, installation and native/csatform acceptance','Final packaging'];dec['inputs']['translations/cs/translation.json']=hashfile(T/'translation.json')
write(C/'special-gate-target.json',special);write(C/'special-gate-decisions.json',dec);write(C/'correction-delta.json',findings)
write(C/'special-gate-proof.json',{'locale':'cs','status':'passed-author-pretranslation-gate; not independent or runtime acceptance','records':515,'review':'All 515 source/target pairs read in two complete bounded batches (260 and 255). All 14 case decisions checked against target context. Five consolidated corrections restore collective Cerberus, hard-to-get phrasing, confinement wording, subjugation syntax and the punishment compliment. Original choice identities and outcome logic retained.','snapshotTargetSha256':hashfile(C/'special-gate-target.json'),'snapshotDecisionsSha256':hashfile(C/'special-gate-decisions.json'),'ordinaryRowAbsent':'local/m.json:L0031','correctionDelta':'evidence/cs/cycle-001/correction-delta.json','limits':['Original-font character coverage only; full layout and native acceptance pending.','Independent review pending.']})
# Ordinary row is authored only after the special-scene gate snapshot.
w['files']['local/m.json']['31']='Díky za hraní!'
final=compile_wording(source,w,'cs',partial=True);assert len(final['translations'])==516
final['scope']='All 516 dialogue-scope records; menus and settings excluded. Author semantic pass complete; independent review pending.'
write(T/'wording.json',w);write(T/'translation.json',final)
dec['inputs']['translations/cs/translation.json']=hashfile(T/'translation.json');dec['pretranslationEvidence']='evidence/cs/cycle-001/special-gate-proof.json';write(T/'dialogue-decisions.json',dec)
k='local/m.json:L0031';rows.append({'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':final['translations'][k]['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']});order={k:i for i,k in enumerate(source['records'])};rows.sort(key=lambda r:order[r['id']]);write(C/'before-review-rows.json',rows)
contexts=[k for k in final['translations'] if k.startswith(('local/3.json:','local/3h.json:','local/4h.json:','local/10_ce.json:','local/11_1.json:','local/8.json:','local/9_4.json:'))]
write(C/'findings.json',{'locale':'cs','reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'findings':findings,'conceptContextIds':contexts});closure=build(C,'cs',C/'closure')
scoped=scope_translation(source,scope,final);write(T/'dialogue-translation.json',scoped);pack=P/'build/cs-dialogue-draft-001';assert not pack.exists();info=core.build_pack(source,'cs',pack,scoped,kind='draft');core.verify_pack(pack)
physical={}
for name in source['files']:
 for i,(text,ending) in enumerate(core.split_table((pack/'files'/name).read_bytes()),1):physical[f'{name}:L{i:04d}']=(text,ending)
excluded=[k for k in source['records'] if k not in scope['included']];assert len(excluded)==70
for k in excluded:assert physical[k]==(source['records'][k]['text'],source['records'][k]['ending'])
for k,r in source['records'].items():assert physical[k][1]==r['ending']
for k,v in final['translations'].items():assert physical[k][0]==v['text']
write(C/'semantic-review.json',{'locale':'cs','status':'author semantic pass complete; independent review pending','reviewedIds':[r['id'] for r in rows],'reviewedCount':516,'reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'finalTranslationSha256':hashfile(T/'translation.json'),'corrections':5,'reviewedFields':['Source fidelity, information order and modality','Speakers, actors, addressees and grammatical gender','Approved terminology and Czech ty/vy, singular polite agreement and collective feminine agreement','Jokes, threats, profanity and callbacks','Choice identity and unchanged original outcome logic','Native multi-row and cross-node sentence continuation'],'ordinaryRowReview':'Thanks for playing! → Díky za hraní!, authored after the saved 515-record gate.','independentReview':'pending; this is an author review only','independentClosure':'evidence/cs/cycle-001/closure/manifest.json','closureCount':closure['closure'],'draft':'build/cs-dialogue-draft-001','limits':['Corpus layout/native resources not built yet','Independent review, platform acceptance and final release packaging pending']})
write(C/'validation.json',{'locale':'cs','status':'passed static draft validation; not release acceptance','packFingerprint':info['fingerprint'],'files':47,'authoredRowsMatched':516,'excludedAndProtectedRowsUnchanged':70,'physicalLineEndingsUnchanged':len(physical),'correctionBatch':'All five proposed target changes compile together; unchanged target rows preserved exactly.','pending':['Corpus layout and native resources','Independent review','Installation/restoration','Native dialogue/csatform acceptance','Final packaging']})
print({'records':516,'corrections':5,'closure':closure,'packFingerprint':info['fingerprint'],'preservedRows':70})
