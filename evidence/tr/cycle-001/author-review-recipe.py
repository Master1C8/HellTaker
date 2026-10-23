from pathlib import Path
from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.build_dialogue_scope import load_scope,scope_translation
from tools.build_dialogue_audit_closure import build
P=core.PROJECT;T=P/'translations/tr';C=P/'evidence/tr/cycle-001';C.mkdir(exist_ok=False)
read=core.read_json
write=lambda p,d:core.atomic_write(p,core.json_bytes(d))
hashfile=lambda p:core.sha(Path(p).read_bytes())
source,scope=load_scope();old=read(T/'translation.json');w=read(T/'wording.json');dec=read(T/'dialogue-decisions.json')
assert len(old['translations'])==515
rows=[{'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':v['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']} for k,v in old['translations'].items()]
write(C/'special-before-rows.json',rows)
changes=[('local/10_az.json:L0011', 'Üstelik araştırmamda henüz işin çok başındayım. Bugün çalışmalarıma katılmak ister misin?', 'Replace the literal scratched-surface construction with natural Turkish expressing that the research has only just begun.'), ('local/10_mo.json:L0009', 'Yozlaşmış bir sapık olduğunu hep biliyordum.', 'Repair the adjective-as-noun construction while retaining both degeneracy and sexual-perversion accusations.'), ('local/11_1.json:L0017', 'Yakın zamanda buradan kurtulamayacağımıza göre...', 'Replace the literal foreseeable-future calque with a natural statement of continued confinement.'), ('local/11_1.json:L0019', 'Birçok adım var. Salgınların Hükümdarı, Çürümenin Muhafızı, Sineklerin Hanımı...', 'Remove the stray demonstrative used for the English trailing article; retain the interrupted title list.'), ('local/8.json:L0008', 'Neyi başarmaya çalışıyorsun? İblisleri kendi iradene köle edebileceğini mi sanıyorsun?', 'Repair the incorrect object case in the causative bow-to-will construction while keeping the enslavement meaning.'), ('local/9_3.json:L0009', 'Şansımı biliyorum, zaten Necropolis’le oynuyordur.', 'Specify playing as the Necropolis faction rather than presenting it as a separate game.'), ('local/9_3.json:L0013', 'Bu kıyafet öldürür! On üzerinden on!', 'Use the natural Turkish hyperbolic compliment while keeping the killing metaphor and ten-out-of-ten score.'), ('local/9h.json:L0008', 'Bir anlığına SANA, kölesi olmak isteyip istemediğini soracağını umdum.', 'Make the offered role explicit: Lucifer would become his slave; remove ambiguity about who offers to serve whom.'), ('localHM/hm_7.json:L0014', 'Lafını ettik, geldi. Justice’ın iyilikleri bitmek bilmiyor.', 'Keep the arrival idiom and warm praise of continuing generosity without the added dog insult of the earlier Turkish proverb.'), ('localHM/hm_7.json:L0020', 'Denek 67, sen yeni bir iblis türünün ilk sağlıklı ve stabil örneğisin.', 'Use biological stability rather than kararlı, which suggests determination of character.')]



findings=[]
for k,after,reason in changes:
 findings.append({'id':k,'before':old['translations'][k]['text'],'after':after,'reason':reason})
 r=source['records'][k];w['files'][r['path']][str(r['line'])]=after
# Validate the complete proposed correction batch before committing authored output.
special=compile_wording(source,w,'tr',partial=True);assert set(special['translations'])==set(old['translations'])
assert {k for k in old['translations'] if old['translations'][k]['text']!=special['translations'][k]['text']}=={k for k,_,_ in changes}
write(T/'wording.json',w);write(T/'translation.json',special)
for case in dec['cases'].values():
 case['status']='author semantic review passed; independent and runtime acceptance pending'
 case['targetBindings']={k:core.sha(special['translations'][k]['text'].encode()) for k in case['targetBindings']}
assert set().union(*(set(c['targetBindings']) for c in dec['cases'].values()))==set(special['translations'])
dec['status']='author pretranslation gate passed; independent review pending';dec['pretranslationGate']='passed-author-review';dec['pending']=['Independent diff review','Corpus resources, installation and native/platform acceptance','Final packaging'];dec['inputs']['translations/tr/translation.json']=hashfile(T/'translation.json')
write(C/'special-gate-target.json',special);write(C/'special-gate-decisions.json',dec);write(C/'correction-delta.json',findings)
write(C/'special-gate-proof.json',{'locale':'tr','status':'passed-author-pretranslation-gate; not independent or runtime acceptance','records':515,'review':'All 515 source/target pairs read in two complete bounded batches (260 and 255). All 14 case decisions checked against target context. Ten consolidated corrections repair literal idioms, grammatical roles, the faction reference, compliment phrasing, slavery-offer direction, generosity praise and biological stability. Original choice identities and outcome logic retained.','snapshotTargetSha256':hashfile(C/'special-gate-target.json'),'snapshotDecisionsSha256':hashfile(C/'special-gate-decisions.json'),'ordinaryRowAbsent':'local/m.json:L0031','correctionDelta':'evidence/tr/cycle-001/correction-delta.json','limits':['Original-font character coverage only; full layout and native acceptance pending.','Independent review pending.']})
# Ordinary row is authored only after the special-scene gate snapshot.
w['files']['local/m.json']['31']='Oynadığın için teşekkürler!'
final=compile_wording(source,w,'tr',partial=True);assert len(final['translations'])==516
final['scope']='All 516 dialogue-scope records; menus and settings excluded. Author semantic pass complete; independent review pending.'
write(T/'wording.json',w);write(T/'translation.json',final)
dec['inputs']['translations/tr/translation.json']=hashfile(T/'translation.json');dec['pretranslationEvidence']='evidence/tr/cycle-001/special-gate-proof.json';write(T/'dialogue-decisions.json',dec)
k='local/m.json:L0031';rows.append({'id':k,'source':source['records'][k]['text'],'sourceSha256':source['records'][k]['sourceSha256'],'target':final['translations'][k]['text'],'runtimeBindings':scope['included'][k]['runtimeBindings']});order={k:i for i,k in enumerate(source['records'])};rows.sort(key=lambda r:order[r['id']]);write(C/'before-review-rows.json',rows)
contexts=[k for k in final['translations'] if k.startswith(('local/10_az.json:','local/10_mo.json:','local/11.json:','local/11_1.json:','local/8.json:','local/9_3.json:','local/9h.json:','localHM/hm_7.json:','localHM/hm_8.json:'))]
write(C/'findings.json',{'locale':'tr','reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'findings':findings,'conceptContextIds':contexts});closure=build(C,'tr',C/'closure')
scoped=scope_translation(source,scope,final);write(T/'dialogue-translation.json',scoped);pack=P/'build/tr-dialogue-draft-001';assert not pack.exists();info=core.build_pack(source,'tr',pack,scoped,kind='draft');core.verify_pack(pack)
physical={}
for name in source['files']:
 for i,(text,ending) in enumerate(core.split_table((pack/'files'/name).read_bytes()),1):physical[f'{name}:L{i:04d}']=(text,ending)
excluded=[k for k in source['records'] if k not in scope['included']];assert len(excluded)==70
for k in excluded:assert physical[k]==(source['records'][k]['text'],source['records'][k]['ending'])
for k,r in source['records'].items():assert physical[k][1]==r['ending']
for k,v in final['translations'].items():assert physical[k][0]==v['text']
write(C/'semantic-review.json',{'locale':'tr','status':'author semantic pass complete; independent review pending','reviewedIds':[r['id'] for r in rows],'reviewedCount':516,'reviewedRowsSha256':hashfile(C/'before-review-rows.json'),'finalTranslationSha256':hashfile(T/'translation.json'),'corrections':10,'reviewedFields':['Source fidelity, information order and modality','Speakers, actors, addressees and grammatical gender','Approved terminology, Turkish familiar/polite forms, gender-neutral grammar with canonical identities and collective voices','Jokes, threats, profanity and callbacks','Choice identity and unchanged original outcome logic','Native multi-row and cross-node sentence continuation'],'ordinaryRowReview':'Thanks for playing! → Oynadığın için teşekkürler!, authored after the saved 515-record gate.','independentReview':'pending; this is an author review only','independentClosure':'evidence/tr/cycle-001/closure/manifest.json','closureCount':closure['closure'],'draft':'build/tr-dialogue-draft-001','limits':['Corpus layout/native resources not built yet','Independent review, platform acceptance and final release packaging pending']})
write(C/'validation.json',{'locale':'tr','status':'passed static draft validation; not release acceptance','packFingerprint':info['fingerprint'],'files':47,'authoredRowsMatched':516,'excludedAndProtectedRowsUnchanged':70,'physicalLineEndingsUnchanged':len(physical),'correctionBatch':'All ten proposed target changes compile together; unchanged target rows preserved exactly.','pending':['Corpus layout and native resources','Independent review','Installation/restoration','Native dialogue/platform acceptance','Final packaging']})
print({'records':516,'corrections':10,'closure':closure,'packFingerprint':info['fingerprint'],'preservedRows':70})
