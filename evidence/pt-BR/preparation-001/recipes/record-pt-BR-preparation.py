from pathlib import Path
from io import BytesIO
import difflib
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
P=core.PROJECT;T=P/'translations/pt-BR';E=P/'evidence/pt-BR/preparation-001';E.mkdir(parents=True,exist_ok=False)
s,scope=load_scope();t=core.read_json(T/'translation.json');assert t==compile_wording(s,core.read_json(T/'wording.json'),'pt-BR',partial=True)
assert set(scope['included'])-set(t['translations'])=={'local/m.json:L0031'}
decisions={
'subject-666':'Keep Cobaia 66, lote experimental 6, Três seis, death of 66 and correction to Cobaia 67. Preserve Cobaia não-66 and anonymous labels until the source reveal. Grammatical cobaia does not change male personal agreement.',
'sin-chain-labels':'Keep ego, ganância, luxúria and desespero in order, uppercase threats and Máquina do Pecado. Punishment is postponed, not cancelled. Excluded Latin phase labels remain unchanged.',
'romance-inversion':'Romantic comedy and an ordinary date are perversions to Modeus; loving too much literally kills. Keep direct proposal, knee threat and recruitment response distinct.',
'skip-meta':'Preserve menu skipping references and distinct MATE AS DUAS / MATE-SE choices. Original branch identities, including anomalous source outcome, remain unchanged.',
'abyss-ritual':'Preserve false Rei do Inferno offer, portal de banimento sem volta, confinement, absence of madness, darkness, loneliness, delayed form reveal, interrupted titles and unreliable narration. Ritual inputs unchanged.',
'maid-callback':'Justice proposes brincar de empregada; Lucifer later is a Demônia Empregada and wants her crown back. Preserve ownership direction and implied offer to make Lucifer a slave.',
'justice-name':'Justice remains a proper name. Preserve a Demônia Incrível and a Demônia da Torta de Maçã. Falando no diabo contrasts with bênção.',
'service-and-coffee':'Professional Pandemonica uses o senhor and polite forms; domestic speech uses você. Preserve serving direction, 1 to 10 rating, first ten, tired/sadistic change, broken fingers, exact 5:15pm and espresso duplo.',
'gaming-double-meaning':'Qual é o seu jogo / jogar com você resolves into estratégia por turnos. Preserve masochistic choice and lethal rejection. Necrópole is a faction. Rhythm advice uses kicking rocks and espinhos.',
'angel-self-deception':'Azazel/Loremaster remain female despite grammatical anjo. Preserve curiosity, student past, disguise claim, missing halo, hesitation and denial without early disclosure.',
'pancake-and-pie-bargain':'Distinguish panquecas, panquecas de chocolate and tortas de maçã. Preserve reward, refusal to surrender Lucy, nós-to-Lucy blame shift and Justice producing another pie.',
'blindness-and-shades':'Justice says sou cega. The 10 pratas wager does not establish laser vision. Preserve sunglasses question and his evasion.',
'domestic-epilogue':'Keep domestic food routine, threats, sexual humor and profanity. Address Cerberus as vocês; collective speech uses nós or a gente. Police are women and still have questions. Abrir remains ending choice.',
'recruitment-choice-consequences':'Keep choices distinct from consequences, including polite choices causing death. Preserve collective Cerberus, speaker identities and action direction.'}
cases={};covered=set()
for case in core.read_json(P/'resources/special-scenes.json')['cases']:
 ids=[k for k in case['sourceBindings'] if k in scope['included']]
 if not ids:continue
 covered.update(ids);cases[case['id']]={'status':'authored preparation; full semantic review pending','decision':decisions[case['id']],'positive':case['positive'],'negative':case['negative'],'targetArtifact':'translations/pt-BR/translation.json','targetBindings':{k:core.sha(t['translations'][k]['text'].encode()) for k in ids}}
assert covered==set(t['translations']) and len(cases)==14
inputs=[core.SOURCE,P/'resources/dialogue-scope.json',P/'resources/special-scenes.json',P/'data/games/helltaker/locales/pt-BR.json',T/'translation.json']
pending=['Full author semantic pass and all-case decision acceptance','Independent diff review','Corpus resources, installation and native/platform acceptance','Final packaging']
d={'schemaVersion':1,'locale':'pt-BR','status':'pretranslation gate pending complete semantic review','sourceFingerprint':s['fingerprint'],'inputs':{str(p.relative_to(P)):core.sha(p.read_bytes()) for p in inputs},'gateRecordCount':515,'cases':cases,'address':'Brazilian você/te in familiar speech; vocês for Cerberus. Professional Pandemonica uses o senhor and polite forms, domestic speech você. Narrator is courteous. Grammatical anjo and cobaia do not change female angel or male subject identities.','technical':'Logical Unicode, original stable IDs and branch/ritual identity. Static original-font cmap checked separately; final corpus layout and actual Brazilian Portuguese runtime remain unverified.','pretranslationGate':'needs-review','pending':pending}
core.atomic_write(T/'dialogue-decisions.json',core.json_bytes(d))
fontpath=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets');blob=fontpath.read_bytes();assert core.sha(blob)==core.read_json(P/'evidence/unity-discovery-v2/source-files.json')['sharedassets0.assets']['sha256'];asset=next(o.assets_file for o in UnityPy.load(blob).objects);font=bytes(asset.objects[358].read_typetree()['m_FontData']);cmap=TTFont(BytesIO(font)).getBestCmap();chars=set(''.join(r['text'] for r in t['translations'].values()));missing=sorted(c for c in chars if ord(c) not in cmap);assert not missing,missing
core.atomic_write(E/'font-coverage.json',core.json_bytes({'locale':'pt-BR','fontObject':358,'fontSha256':core.sha(font),'assetSha256':core.sha(blob),'uniqueCharacters':len(chars),'missingCharacters':missing,'status':'static cmap coverage passed; layout, bold, runtime and progression not accepted'}))
negative=P/'build/pt-BR-preparation-must-not-pack';assert not negative.exists()
try:core.build_pack(s,'pt-BR',negative,t,kind='draft')
except core.LocalizationError as error:assert str(error)=='Translation must cover every visible source ID';rejection=str(error)
else:raise AssertionError('Incomplete preparation packaged')
assert not negative.exists()
report={'locale':'pt-BR','status':'515-record special-scene preparation; no full semantic or release acceptance','sourceFingerprint':s['fingerprint'],'glossarySha256':t['glossarySha256'],'translationSha256':core.sha((T/'translation.json').read_bytes()),'wordingSha256':core.sha((T/'wording.json').read_bytes()),'records':515,'requiredRecords':516,'coveredCases':14,'ordinaryRowDeferred':'local/m.json:L0031','authoring':'All Brazilian Portuguese wording directly authored by the assigned model from canonical English and approved Brazilian Portuguese glossary. Scripts transferred explicit wording and validated it; no external translation service or model.','wordingValidation':'515 exact scoped IDs and source hashes; compiler validates protected controls/numbers and framing; no protected or excluded record authored. Earlier batch content preserved during later application.','negativeBuild':{'reason':rejection,'outputCreated':False},'pending':pending,'usage':{'phase':'Brazilian Portuguese preparation','inputTokens':None,'cachedInputTokens':None,'outputTokens':None,'reasoningTokens':None,'note':'Phase-specific request telemetry unavailable; no estimates substituted.'}}
core.atomic_write(E/'report.json',core.json_bytes(report))
f=P/'CHECKPOINT.json';before=f.read_text();(P/'build/pt-BR-checkpoint-before.json').write_text(before);x=core.read_json(f);assert 'brazilianPortuguese' not in x['dialogueLocalization'];x['dialogueLocalization']['brazilianPortuguese']={'locale':'pt-BR','processBinding':'processBinding','stage':'translate-edit: all special-scene records prepared; full semantic pass and ordinary-row gate pending','sourceFingerprint':s['fingerprint'],'inventorySha256':core.sha(core.SOURCE.read_bytes()),'glossarySha256':t['glossarySha256'],'feasibilityMatrix':'evidence/feasibility-matrix.json','feasibility':'Current corpus static cmap passed; Brazilian Portuguese native/full-corpus layout unverified. Bounded special-scene preparation continues within active all-locale goal; no runtime acceptance.','requiredRecords':516,'authoredRecords':515,'address':d['address'],'editorial':'Full author semantic review pending; no independent acceptance.','resources':f'All {len(chars)} authored characters covered by original font 358 cmap; no corpus layout/native acceptance.','runtime':'not-run','next':'Read all 515 English/Brazilian Portuguese pairs, collect consolidated corrections, pass special-scene decisions, then author ordinary thanks row.','wording':'translations/pt-BR/wording.json','compiledDraft':'translations/pt-BR/translation.json','specialDecisions':'translations/pt-BR/dialogue-decisions.json','evidence':'evidence/pt-BR/preparation-001/report.json'}
core.atomic_write(f,core.json_bytes(x));after=f.read_text();(P/'build/pt-BR-checkpoint.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/CHECKPOINT.json',tofile='b/CHECKPOINT.json')))
print({'records':515,'cases':14,'glyphs':len(chars),'incompleteBuildRejected':True})
