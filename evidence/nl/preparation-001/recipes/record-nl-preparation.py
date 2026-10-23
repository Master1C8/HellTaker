from pathlib import Path
from io import BytesIO
import difflib
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
P=core.PROJECT;T=P/'translations/nl';E=P/'evidence/nl/preparation-001';E.mkdir(parents=True,exist_ok=False)
s,scope=load_scope();t=core.read_json(T/'translation.json');assert t==compile_wording(s,core.read_json(T/'wording.json'),'nl',partial=True)
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
decisions={
'subject-666':'Keep Proefpersoon 66, experimentele reeks 6, Drie zessen, death of 66 and correction to Proefpersoon 67. Preserve Proefpersoon Niet-66 and anonymous labels until the source reveal.',
'sin-chain-labels':'Keep ego, hebzucht, wellust and wanhoop in order, uppercase threats and Zondemachine. Punishment is postponed, not cancelled. Excluded Latin phase labels remain unchanged.',
'romance-inversion':'Romantic comedy and an ordinary date are perversions to Modeus; excessive love kills. Preserve direct proposal, knee threat and recruitment response.',
'skip-meta':'Preserve menu skipping and distinct DOOD ZE ALLEBEI / DOOD JEZELF choices. Original branch identities, including anomalous source outcome, remain unchanged.',
'abyss-ritual':'Preserve false Koning van de Hel offer, verbanningsportaal zonder terugweg, confinement, absence of madness, darkness, loneliness, delayed form reveal, interrupted titles and unreliable narration. Ritual inputs unchanged.',
'maid-callback':'Justice proposes dienstmeisje spelen; Lucifer later is de Dienstmeiddemon and wants her crown back. Preserve ownership direction and implied offer to enslave Lucifer.',
'justice-name':'Justice remains a proper name. Preserve de Geweldige Demon and de Appeltaartdemon; Als je het over de duivel hebt contrasts with zegen.',
'service-and-coffee':'Professional Pandemonica uses u; domestic Pandemonica uses je. Preserve serving direction, 1 to 10 rating, first ten, tired/sadistic change, broken fingers, exact 5:15pm and dubbele espresso.',
'gaming-double-meaning':'Welk spelletje speel jij / met je spelen resolves into beurtgebaseerde strategiespellen. Preserve masochistic choice and lethal rejection. Necropolis is a faction. Rhythm advice uses rocks and stekels.',
'angel-self-deception':'Azazel/Loremaster remain female with engelenstudente and feminine personal references. Preserve curiosity, student past, disguise claim, missing halo, hesitation and denial without early disclosure.',
'pancake-and-pie-bargain':'Distinguish pannenkoeken, chocoladepannenkoeken and appeltaarten. Preserve reward, refusal to surrender Lucy, we-to-Lucy blame shift and Justice producing another pie.',
'blindness-and-shades':'Justice explicitly says ik blind ben. The 10 piek wager does not establish laser vision. Preserve sunglasses question and his evasion.',
'domestic-epilogue':'Preserve domestic food routine, threats, sexual humor and profanity. Cerberus uses wij/ons and receives jullie; police remain women and still have questions. Opendoen remains ending choice.',
'recruitment-choice-consequences':'Keep choices distinct from consequences, including polite choices causing death. Preserve collective Cerberus, speaker identities and action direction.'}
cases={};covered=set()
for case in core.read_json(P/'resources/special-scenes.json')['cases']:
 ids=[k for k in case['sourceBindings'] if k in scope['included']]
 if not ids:continue
 covered.update(ids);cases[case['id']]={'status':'authored preparation; full semantic review pending','decision':decisions[case['id']],'positive':case['positive'],'negative':case['negative'],'targetArtifact':'translations/nl/translation.json','targetBindings':{k:core.sha(t['translations'][k]['text'].encode()) for k in ids}}
assert covered==set(t['translations']) and len(cases)==14
inputs=[core.SOURCE,P/'resources/dialogue-scope.json',P/'resources/special-scenes.json',P/'data/games/helltaker/locales/nl.json',T/'translation.json']
pending=['Full author semantic pass and all-case decision acceptance','Independent diff review','Corpus resources, installation and native/platform acceptance','Final packaging']
d={'schemaVersion':1,'locale':'nl','status':'pretranslation gate pending complete semantic review','sourceFingerprint':s['fingerprint'],'inputs':{str(p.relative_to(P)):core.sha(p.read_bytes()) for p in inputs},'gateRecordCount':515,'cases':cases,'address':'Informal je/jij in familiar speech and courteous narration; jullie for Cerberus. Professional Pandemonica uses u, domestic speech je. Lucy addresses Loremaster with u. Women retain zij/haar; male protagonists hij/hem; collective Cerberus wij/ons.','technical':'Logical Unicode, original stable IDs and branch/ritual identity. Static original-font cmap checked separately; final corpus layout and actual Dutch runtime remain unverified.','pretranslationGate':'needs-review','pending':pending}
core.atomic_write(T/'dialogue-decisions.json',core.json_bytes(d))
fontpath=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets');blob=fontpath.read_bytes();assert core.sha(blob)==core.read_json(P/'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256'];asset=next(o.assets_file for o in UnityPy.load(blob).objects);font=bytes(asset.objects[358].read_typetree()['m_FontData']);cmap=TTFont(BytesIO(font)).getBestCmap();chars=set(''.join(r['text'] for r in t['translations'].values()));missing=sorted(c for c in chars if ord(c) not in cmap);assert not missing,missing
core.atomic_write(E/'font-coverage.json',core.json_bytes({'locale':'nl','fontObject':358,'fontSha256':core.sha(font),'assetSha256':core.sha(blob),'uniqueCharacters':len(chars),'missingCharacters':missing,'status':'static cmap coverage passed; layout, bold, runtime and progression not accepted'}))
negative=P/'build/nl-preparation-must-not-pack';assert not negative.exists()
try:core.build_pack(s,'nl',negative,t,kind='draft')
except core.LocalizationError as error:assert str(error)=='Translation must cover every visible source ID';rejection=str(error)
else:raise AssertionError('Incomplete preparation packaged')
assert not negative.exists()
report={'locale':'nl','status':'515-record special-scene preparation; no full semantic or release acceptance','sourceFingerprint':s['fingerprint'],'glossarySha256':t['glossarySha256'],'translationSha256':core.sha((T/'translation.json').read_bytes()),'wordingSha256':core.sha((T/'wording.json').read_bytes()),'records':515,'requiredRecords':516,'coveredCases':14,'ordinaryRowDeferred':'local/m.json:L0031','authoring':'All Dutch wording directly authored by the assigned model from canonical English and approved Dutch glossary. Scripts transferred explicit wording and validated it; no external translation service or model.','wordingValidation':'515 exact scoped IDs and source hashes; compiler validates protected controls/numbers and framing; no protected or excluded record authored. Earlier batch content preserved during later application.','negativeBuild':{'reason':rejection,'outputCreated':False},'pending':pending,'usage':{'phase':'Dutch preparation','inputTokens':None,'cachedInputTokens':None,'outputTokens':None,'reasoningTokens':None,'note':'Phase-specific request telemetry unavailable; no estimates substituted.'}}
core.atomic_write(E/'report.json',core.json_bytes(report))
f=P/'CHECKPOINT.json';before=f.read_text();(P/'build/nl-checkpoint-before.json').write_text(before);x=core.read_json(f);assert 'dutch' not in x['dialogueLocalization'];x['dialogueLocalization']['dutch']={'locale':'nl','processBinding':'processBinding','stage':'translate-edit: all special-scene records prepared; full semantic pass and ordinary-row gate pending','sourceFingerprint':s['fingerprint'],'inventorySha256':core.sha(core.SOURCE.read_bytes()),'glossarySha256':t['glossarySha256'],'feasibilityMatrix':'evidence/feasibility-matrix.json','feasibility':'Current corpus static cmap passed; Dutch native/full-corpus layout unverified. Bounded special-scene preparation continues within active all-locale goal; no runtime acceptance.','requiredRecords':516,'authoredRecords':515,'address':d['address'],'editorial':'Full author semantic review pending; no independent acceptance.','resources':f'All {len(chars)} authored characters covered by original font 358 cmap; no corpus layout/native acceptance.','runtime':'not-run','next':'Read all 515 English/Dutch pairs, collect consolidated corrections, pass special-scene decisions, then author ordinary thanks row.','wording':'translations/nl/wording.json','compiledDraft':'translations/nl/translation.json','specialDecisions':'translations/nl/dialogue-decisions.json','evidence':'evidence/nl/preparation-001/report.json'}
core.atomic_write(f,core.json_bytes(x));after=f.read_text();(P/'build/nl-checkpoint.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/CHECKPOINT.json',tofile='b/CHECKPOINT.json')))
print({'records':515,'cases':14,'glyphs':len(chars),'incompleteBuildRejected':True})
