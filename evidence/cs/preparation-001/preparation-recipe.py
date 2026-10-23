from pathlib import Path
from io import BytesIO
import difflib
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
P=core.PROJECT;T=P/'translations/cs';E=P/'evidence/cs/preparation-001';E.mkdir(parents=True,exist_ok=False)
s,scope=load_scope();t=core.read_json(T/'translation.json');assert t==compile_wording(s,core.read_json(T/'wording.json'),'cs',partial=True)
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
decisions={
'subject-666':'Keep Subjekt 66, 6. experimentální série, Tři šestky, death yesterday, correction to Subjekt 67 and Subjekt ne-66. Anonymous labels retain the source reveal boundary.',
'sin-chain-labels':'Retain ego, chamtivost, chtíč and zoufalství in order, uppercase threats and Stroj Hříchu. Punishment is delayed rather than cancelled. Excluded Latin labels stay unchanged.',
'romance-inversion':'Modeus considers romantická komedie and a date sexually perverse; excessive love kills. Preserve direct proposition, broken knees and recruitment outcome.',
'skip-meta':'Retain menu skipping and distinct ZABÍT OBĚ / ZABÍT SE choices. Keep the original branch identities and anomalous source outcome without repairing game logic.',
'abyss-ritual':'Retain false Král Pekla promise, jednosměrný portál vyhnanství, permanent confinement, lack of madness, darkness, loneliness, delayed form reveal and unreliable narration. Ritual inputs stay unchanged.',
'maid-callback':'Justice proposes playing a služebná; Lucifer later becomes Démonka-Služebná and seeks her crown. Preserve ownership direction and the offer that Lucifer become enslaved.',
'justice-name':'Justice remains a proper name, with Úžasná Démonka and Démonka Jablečného Koláče. My o čertu retains the devil idiom before the generosity compliment.',
'service-and-coffee':'Professional Pandemonica uses vy with masculine singular past agreement; domestic speech ty. Retain serving direction, 1 to 10 rating, first ten, tired/sadistic shift, broken fingers, exact 5:15pm and dvojité espresso.',
'gaming-double-meaning':'Na co si hraješ? and S tebou bych si rád zahrál resolve into tahové strategie. Preserve masochistic choice and lethal outcome. Nekropole is a faction, not another game; rhythmic advice retains stones and bodce.',
'angel-self-deception':'Azazel/Loremaster retain feminine personal agreement despite grammatical anděl. Keep student past, curiosity, disguise claim, missing halo, interruption and denial without revealing identity early.',
'pancake-and-pie-bargain':'Distinguish palačinky, čokoládové palačinky and jablečné koláče. Keep reward, refusal to surrender Lucy, feminine we-to-Lucy blame shift and Justice making another pie.',
'blindness-and-shades':'Justice explicitly says jsem slepá. The 10 babek wager remains conditional and does not establish laser sight. Preserve glasses question and evasion.',
'domestic-epilogue':'Retain food routine, threats, sexual humor and profanity. Cerberus uses collective feminine plural; police remain women and still have questions. Otevřít remains the ending choice.',
'recruitment-choice-consequences':'Retain distinct choice meanings and original outcomes, including apparently polite fatal choices. Preserve collective Cerberus, speaker genders, masculine protagonist and action direction.'}
cases={};covered=set()
for case in core.read_json(P/'resources/special-scenes.json')['cases']:
 ids=[k for k in case['sourceBindings'] if k in scope['included']]
 if not ids:continue
 covered.update(ids);cases[case['id']]={'status':'authored preparation; full semantic review pending','decision':decisions[case['id']],'positive':case['positive'],'negative':case['negative'],'targetArtifact':'translations/cs/translation.json','targetBindings':{k:core.sha(t['translations'][k]['text'].encode()) for k in ids}}
assert covered==set(t['translations']) and len(cases)==14
inputs=[core.SOURCE,P/'resources/dialogue-scope.json',P/'resources/special-scenes.json',P/'data/games/helltaker/locales/cs.json',T/'translation.json']
pending=['Full author semantic pass and all-case decision acceptance','Independent diff review','Corpus resources, installation and native/csatform acceptance','Final packaging']
d={'schemaVersion':1,'locale':'cs','status':'pretranslation gate pending complete semantic review','sourceFingerprint':s['fingerprint'],'inputs':{str(p.relative_to(P)):core.sha(p.read_bytes()) for p in inputs},'gateRecordCount':515,'cases':cases,'address':'Familiar ty for most dialogue and narrator listener. Professional Pandemonica uses vy with masculine singular agreement; domestic ty. Lucy uses formal vy to Loremaster. Women use feminine agreement, male protagonists masculine, collective Cerberus feminine plural.','technical':'Logical Unicode, original stable IDs and branch/ritual identity. Static original-font cmap checked separately; final corpus layout and actual Czech runtime remain unverified.','pretranslationGate':'needs-review','pending':pending}
core.atomic_write(T/'dialogue-decisions.json',core.json_bytes(d))
fontpath=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets');blob=fontpath.read_bytes();assert core.sha(blob)==core.read_json(P/'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256'];asset=next(o.assets_file for o in UnityPy.load(blob).objects);font=bytes(asset.objects[358].read_typetree()['m_FontData']);cmap=TTFont(BytesIO(font)).getBestCmap();chars=set(''.join(r['text'] for r in t['translations'].values()));missing=sorted(c for c in chars if ord(c) not in cmap);assert not missing,missing
core.atomic_write(E/'font-coverage.json',core.json_bytes({'locale':'cs','fontObject':358,'fontSha256':core.sha(font),'assetSha256':core.sha(blob),'uniqueCharacters':len(chars),'missingCharacters':missing,'status':'static cmap coverage passed; layout, bold, runtime and progression not accepted'}))
negative=P/'build/cs-preparation-must-not-pack';assert not negative.exists()
try:core.build_pack(s,'cs',negative,t,kind='draft')
except core.LocalizationError as error:assert str(error)=='Translation must cover every visible source ID';rejection=str(error)
else:raise AssertionError('Incomplete preparation packaged')
assert not negative.exists()
report={'locale':'cs','status':'515-record special-scene preparation; no full semantic or release acceptance','sourceFingerprint':s['fingerprint'],'glossarySha256':t['glossarySha256'],'translationSha256':core.sha((T/'translation.json').read_bytes()),'wordingSha256':core.sha((T/'wording.json').read_bytes()),'records':515,'requiredRecords':516,'coveredCases':14,'ordinaryRowDeferred':'local/m.json:L0031','authoring':'All Czech wording directly authored by the assigned model from canonical English and approved Czech glossary. Scripts transferred explicit wording and validated it; no external translation service or model.','wordingValidation':'515 exact scoped IDs and source hashes; compiler validates protected controls/numbers and framing; no protected or excluded record authored. Earlier batch content preserved during later application.','negativeBuild':{'reason':rejection,'outputCreated':False},'pending':pending,'usage':{'phase':'Czech preparation','inputTokens':None,'cachedInputTokens':None,'outputTokens':None,'reasoningTokens':None,'note':'Phase-specific request telemetry unavailable; no estimates substituted.'}}
core.atomic_write(E/'report.json',core.json_bytes(report))
print({'records':515,'cases':14,'glyphs':len(chars),'incompleteBuildRejected':True})
