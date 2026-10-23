from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.build_dialogue_scope import load_scope,scope_translation
from tools.build_dialogue_audit_closure import build
P=core.PROJECT;T=P/'translations/hu';C=P/'evidence/hu/cycle-001';C.mkdir(exist_ok=False)
read=core.read_json
write=lambda p,d:core.atomic_write(p,core.json_bytes(d))
hashfile=lambda p:core.sha(Path(p).read_bytes())
source,scope=load_scope();old=read(T/'translation.json');w=read(T/'wording.json');dec=read(T/'dialogue-decisions.json')
assert len(old['translations'])==515
rows=[{'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':v['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']} for k,v in old['translations'].items()]
write(C/'special-before-rows.json',rows)
changes=[('local/3.json:L0002', 'Ember vagy? Igazi ember? Kérünk, vigyél magaddal minket.', 'Use plural Kérünk instead of singular Kérlek for the collective Cerberus voice.'), ('local/10_ce.json:L0007', 'Miért van a rendőrség az ajtóban?', 'Keep the collective police reference rather than narrowing it to one officer; the scene contains two women.'), ('local/4h.json:L0007', 'Kéreti magát, de talán ki tudod ismerni.', 'Replace the literal hard-to-get construction with the natural Hungarian idiom while retaining the prospect of understanding Malina.'), ('local/9h.json:L0008', 'Egy pillanatra azt reméltem, hogy TÉGED kér meg, hogy légy a rabszolgája.', 'Remove the ambiguity of calling Lucifer a slave; the joke is an offer that Lucifer become his slave.'), ('localHM/hm_7.json:L0014', 'Emlegetett szamár. Justice valóságos áldás, folyton megajándékoz minket.', 'Replace a literal gift-that-gives construction with natural Hungarian praise of continuing generosity, retaining the arrival idiom.')]



findings=[]
for k,after,reason in changes:
 findings.append({'id':k,'before':old['translations'][k]['text'],'after':after,'reason':reason})
 r=source['records'][k];w['files'][r['path']][str(r['line'])]=after
# Validate the complete proposed correction batch before committing authored output.
special=compile_wording(source,w,'hu',partial=True);assert set(special['translations'])==set(old['translations'])
assert {k for k in old['translations'] if old['translations'][k]['text']!=special['translations'][k]['text']}=={k for k,_,_ in changes}
write(T/'wording.json',w);write(T/'translation.json',special)
for case in dec['cases'].values():
 case['status']='author semantic review passed; independent and runtime acceptance pending'
 case['targetBindings']={k:core.sha(special['translations'][k]['text'].encode()) for k in case['targetBindings']}
assert set().union(*(set(c['targetBindings']) for c in dec['cases'].values()))==set(special['translations'])
dec['status']='author pretranslation gate passed; independent review pending';dec['pretranslationGate']='passed-author-review';dec['pending']=['Independent diff review','Corpus resources, installation and native/huatform acceptance','Final packaging'];dec['inputs']['translations/hu/translation.json']=hashfile(T/'translation.json')
write(C/'special-gate-target.json',special);write(C/'special-gate-decisions.json',dec);write(C/'correction-delta.json',findings)
write(C/'special-gate-proof.json',{'locale':'hu','status':'passed-author-pretranslation-gate; not independent or runtime acceptance','records':515,'review':'All 515 source/target pairs read in two complete bounded batches (260 and 255). All 14 case decisions checked against target context. Five consolidated corrections restore collective Cerberus and police references, natural hard-to-get phrasing, the slavery-offer direction and natural praise of generosity. Original choice identities and outcome logic retained.','snapshotTargetSha256':hashfile(C/'special-gate-target.json'),'snapshotDecisionsSha256':hashfile(C/'special-gate-decisions.json'),'ordinaryRowAbsent':'local/m.json:L0031','correctionDelta':'evidence/hu/cycle-001/correction-delta.json','limits':['Original-font character coverage only; full layout and native acceptance pending.','Independent review pending.']})
# Ordinary row is authored only after the special-scene gate snapshot.
w['files']['local/m.json']['31']='Köszönjük, hogy játszottál!'
final=compile_wording(source,w,'hu',partial=True);assert len(final['translations'])==516
final['scope']='All 516 dialogue-scope records; menus and settings excluded. Author semantic pass complete; independent review pending.'
write(T/'wording.json',w);write(T/'translation.json',final)
dec['inputs']['translations/hu/translation.json']=hashfile(T/'translation.json');dec['pretranslationEvidence']='evidence/hu/cycle-001/special-gate-proof.json';write(T/'dialogue-decisions.json',dec)
k='local/m.json:L0031';rows.append({'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':final['translations'][k]['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']});order={k:i for i,k in enumerate(source['records'])};rows.sort(key=lambda r:order[r['id']]);write(C/'before-review-rows.json',rows)
contexts=[k for k in final['translations'] if k.startswith(('local/3.json:','local/4h.json:','local/10_ce.json:','local/10_ed.json:','local/9h.json:','localHM/hm_7.json:','localHM/hm_8.json:'))]
write(C/'findings.json',{'locale':'hu','reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'findings':findings,'conceptContextIds':contexts});closure=build(C,'hu',C/'closure')
scoped=scope_translation(source,scope,final);write(T/'dialogue-translation.json',scoped);pack=P/'build/hu-dialogue-draft-001';assert not pack.exists();info=core.build_pack(source,'hu',pack,scoped,kind='draft');core.verify_pack(pack)
physical={}
for name in source['files']:
 for i,(text,ending) in enumerate(core.split_table((pack/'files'/name).read_bytes()),1):physical[f'{name}:L{i:04d}']=(text,ending)
excluded=[k for k in source['records'] if k not in scope['included']];assert len(excluded)==70
for k in excluded:assert physical[k]==(source['records'][k]['text'],source['records'][k]['ending'])
for k,r in source['records'].items():assert physical[k][1]==r['ending']
for k,v in final['translations'].items():assert physical[k][0]==v['text']
write(C/'semantic-review.json',{'locale':'hu','status':'author semantic pass complete; independent review pending','reviewedIds':[r['id'] for r in rows],'reviewedCount':516,'reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'finalTranslationSha256':hashfile(T/'translation.json'),'corrections':5,'reviewedFields':['Source fidelity, information order and modality','Speakers, actors, addressees and grammatical gender','Approved terminology, Hungarian familiar/polite forms, gender-neutral grammar with canonical identities and collective voices','Jokes, threats, profanity and callbacks','Choice identity and unchanged original outcome logic','Native multi-row and cross-node sentence continuation'],'ordinaryRowReview':'Thanks for playing! → Köszönjük, hogy játszottál!, authored after the saved 515-record gate.','independentReview':'pending; this is an author review only','independentClosure':'evidence/hu/cycle-001/closure/manifest.json','closureCount':closure['closure'],'draft':'build/hu-dialogue-draft-001','limits':['Corpus layout/native resources not built yet','Independent review, platform acceptance and final release packaging pending']})
write(C/'validation.json',{'locale':'hu','status':'passed static draft validation; not release acceptance','packFingerprint':info['fingerprint'],'files':47,'authoredRowsMatched':516,'excludedAndProtectedRowsUnchanged':70,'physicalLineEndingsUnchanged':len(physical),'correctionBatch':'All five proposed target changes compile together; unchanged target rows preserved exactly.','pending':['Corpus layout and native resources','Independent review','Installation/restoration','Native dialogue/huatform acceptance','Final packaging']})
print({'records':516,'corrections':5,'closure':closure,'packFingerprint':info['fingerprint'],'preservedRows':70})
