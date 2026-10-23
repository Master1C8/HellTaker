from pathlib import Path
from io import BytesIO
import difflib
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
P=core.PROJECT;T=P/'translations/pl';E=P/'evidence/pl/preparation-001';E.mkdir(parents=True,exist_ok=False)
s,scope=load_scope();t=core.read_json(T/'translation.json');assert t==compile_wording(s,core.read_json(T/'wording.json'),'pl',partial=True)
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
decisions={
'subject-666':'Retain Obiekt 66, 6. partii, Trzy szóstki, death yesterday and correction to Obiekt 67. Obiekt nie-66 preserves the failed omen; anonymous labels retain reveal order.',
'sin-chain-labels':'Keep ego, chciwość, żądza and rozpacz in order, Maszyna Grzechu and uppercase threats. Punishment is postponed, never cancelled. Excluded Latin phase labels remain unchanged.',
'romance-inversion':'Modeus treats komedia romantyczna and a date as sexual perversion. Preserve the direct proposal, broken-knee threat, excessive love causing death and recruitment branch.',
'skip-meta':'Keep menu-skip references and distinct ZABIJ OBIE / ZABIJ SIĘ choices. Preserve original branch identities and anomalous source outcome rather than repairing game logic.',
'abyss-ritual':'Preserve false Król Piekła promise, portal wygnania bez powrotu, permanent confinement, lack of madness, darkness, loneliness, delayed form reveal and unreliable narrator. Ritual input identity unchanged.',
'maid-callback':'Justice suggests odgrywanie pokojówki; Lucifer becomes Demonka Pokojówka and wants her crown back. Maintain direction of ownership and the proposal that Lucifer become a slave.',
'justice-name':'Justice stays a proper name with Odjazdowa Demonka and Demonka Szarlotki titles. O wilku mowa is the Polish arrival idiom; the ensuing line retains her welcome generosity.',
'service-and-coffee':'Professional Pandemonica addresses the male protagonist as pan; domestic speech uses ty. Retain serving direction, 1 to 10 rating, first ten, tired/sadistic change, broken fingers, exact 5:15pm and podwójne espresso.',
'gaming-double-meaning':'W co ty pogrywasz? and Chętnie bym z tobą pograł preserve suspicion, flirtation and gaming resolution. Keep masochistic response and lethal rejection. Nekropolia remains a faction; rhythmic spike advice retains kicked rocks.',
'angel-self-deception':'Female Azazel/Loremaster retains feminine personal agreement despite grammatical anioł. Keep student past, curiosity, disguise claim, missing halo, interrupted recognition and denial; no early identity disclosure.',
'pancake-and-pie-bargain':'Distinguish naleśniki, czekoladowe naleśniki and szarlotki. Preserve Lucy refusal, reward, feminine we-to-Lucy blame shift and Justice baking more pie.',
'blindness-and-shades':'Justice says jestem niewidoma. The 10 dolców wager is conditional, not proof of laser eyes. Keep sunglasses question and protagonist evasion.',
'domestic-epilogue':'Keep food routine, sexual humor, threats and profanity. Cerberus speaks as feminine plural and is addressed accordingly; police remain women, still asking questions. Otwórz remains the ending choice.',
'recruitment-choice-consequences':'Keep distinct choices and original outcomes, including apparently polite fatal choices. Preserve female cast, masculine protagonist, collective Cerberus and action direction.'}
cases={};covered=set()
for case in core.read_json(P/'resources/special-scenes.json')['cases']:
 ids=[k for k in case['sourceBindings'] if k in scope['included']]
 if not ids:continue
 covered.update(ids);cases[case['id']]={'status':'authored preparation; full semantic review pending','decision':decisions[case['id']],'positive':case['positive'],'negative':case['negative'],'targetArtifact':'translations/pl/translation.json','targetBindings':{k:core.sha(t['translations'][k]['text'].encode()) for k in ids}}
assert covered==set(t['translations']) and len(cases)==14
inputs=[core.SOURCE,P/'resources/dialogue-scope.json',P/'resources/special-scenes.json',P/'data/games/helltaker/locales/pl.json',T/'translation.json']
pending=['Full author semantic pass and all-case decision acceptance','Independent diff review','Corpus resources, installation and native/platform acceptance','Final packaging']
d={'schemaVersion':1,'locale':'pl','status':'pretranslation gate pending complete semantic review','sourceFingerprint':s['fingerprint'],'inputs':{str(p.relative_to(P)):core.sha(p.read_bytes()) for p in inputs},'gateRecordCount':515,'cases':cases,'address':'Familiar ty with masculine singular protagonist and narrator listener; professional Pandemonica pan, domestic ty. Lucy addresses Loremaster as pani. Female speakers retain feminine agreement; collective Cerberus feminine plural.','technical':'Logical Unicode, original stable IDs and branch/ritual identity. Static original-font cmap checked separately; final corpus layout and actual Polish runtime remain unverified.','pretranslationGate':'needs-review','pending':pending}
core.atomic_write(T/'dialogue-decisions.json',core.json_bytes(d))
fontpath=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets');blob=fontpath.read_bytes();assert core.sha(blob)==core.read_json(P/'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256'];asset=next(o.assets_file for o in UnityPy.load(blob).objects);font=bytes(asset.objects[358].read_typetree()['m_FontData']);cmap=TTFont(BytesIO(font)).getBestCmap();chars=set(''.join(r['text'] for r in t['translations'].values()));missing=sorted(c for c in chars if ord(c) not in cmap);assert not missing,missing
core.atomic_write(E/'font-coverage.json',core.json_bytes({'locale':'pl','fontObject':358,'fontSha256':core.sha(font),'assetSha256':core.sha(blob),'uniqueCharacters':len(chars),'missingCharacters':missing,'status':'static cmap coverage passed; layout, bold, runtime and progression not accepted'}))
negative=P/'build/pl-preparation-must-not-pack';assert not negative.exists()
try:core.build_pack(s,'pl',negative,t,kind='draft')
except core.LocalizationError as error:assert str(error)=='Translation must cover every visible source ID';rejection=str(error)
else:raise AssertionError('Incomplete preparation packaged')
assert not negative.exists()
report={'locale':'pl','status':'515-record special-scene preparation; no full semantic or release acceptance','sourceFingerprint':s['fingerprint'],'glossarySha256':t['glossarySha256'],'translationSha256':core.sha((T/'translation.json').read_bytes()),'wordingSha256':core.sha((T/'wording.json').read_bytes()),'records':515,'requiredRecords':516,'coveredCases':14,'ordinaryRowDeferred':'local/m.json:L0031','authoring':'All Polish wording directly authored by the assigned model from canonical English and approved Polish glossary. Scripts transferred explicit wording and validated it; no external translation service or model.','wordingValidation':'515 exact scoped IDs and source hashes; compiler validates protected controls/numbers and framing; no protected or excluded record authored. Earlier batch content preserved during later application.','negativeBuild':{'reason':rejection,'outputCreated':False},'pending':pending,'usage':{'phase':'Polish preparation','inputTokens':None,'cachedInputTokens':None,'outputTokens':None,'reasoningTokens':None,'note':'Phase-specific request telemetry unavailable; no estimates substituted.'}}
core.atomic_write(E/'report.json',core.json_bytes(report))
print({'records':515,'cases':14,'glyphs':len(chars),'incompleteBuildRejected':True})
