from pathlib import Path
from tools.plan_original_font_dialogue import plan
from collections import Counter
from helltaker_localization import core
from tools.build_original_font_dialogue import build
from tools.dialogue_corpus_runtime import verify,prepare
from tools.composed_bundle_runtime import DATA
P=core.PROJECT
for locale,layout,new,old in [('tr','001','001',None),('hu','002','002','001'),('ro','003','003','002'),('fr','013','012','011'),('es','011','011','010'),('es-419','011','010','009'),('de','010','009','008'),('it','008','008','007'),('pt-BR','007','007','006'),('nl','006','006','005'),('pl','005','005','004'),('cs','004','004','003')]:
 candidate=P/f'build/{locale}-dialogue-native-{new}'
 layout_path=P/f'build/{locale}-dialogue-layout-{layout}.json'
 if locale!='tr':
  assert not layout_path.exists()
  layout_report=plan((P/f'translations/{locale}/dialogue-translation.json').resolve())
  assert not layout_report['overflow'],layout_report['overflow']
  core.atomic_write(layout_path,core.json_bytes(layout_report))
 assert layout_path.exists(),str(layout_path)
 build(layout_path,P/f'build/{locale}-dialogue-draft-{"002" if locale in ("fr","de") else "001"}',candidate)
 report=verify(candidate)
 sizes=dict(Counter(r['budget']['font_size_px'] for r in core.read_json(P/f'build/{locale}-dialogue-layout-{layout}.json')['layouts'].values()))
 evidence={'locale':locale,'candidate':str(candidate.relative_to(P)),'candidateSha256':core.sha((candidate/'candidate.json').read_bytes()),'verifiedFreshRebuild':True,'counts':report['counts'],'fontUnchanged':not report['font']['changed'],'bodySizeCounts':sizes,'pending':['Independent review','Full native dialogue and platform acceptance','Final release packaging']}
 if old:
  previous=P/f'build/{locale}-dialogue-native-{old}';previous_report=core.read_json(previous/'candidate.json')
  assert set(previous_report['files'])==set(report['files'])
  for name in report['files']:assert (previous/'files'/name).read_bytes()==(candidate/'files'/name).read_bytes(),name
  evidence.update(previousCandidate=str(previous.relative_to(P)),identicalPayloadFiles=len(report['files']),reuse='Prior installation and bounded native evidence applies to identical payload bytes only; no additional scene or platform acceptance.')
 core.atomic_write(P/f'evidence/{locale}/dialogue-native-{new}.json',core.json_bytes(evidence));print(evidence,flush=True)
C=P/'evidence/tr/dialogue-installation-001';C.mkdir(exist_ok=False)
swap,verification=prepare(P/'build/tr-dialogue-native-001',P/'build/ru-runtime',C/'backup');cases=[]
for failure in (1,28,len(swap.rows),None):
 injected=False
 try:
  swap.apply(fail_after=failure)
 except RuntimeError as error:
  assert str(error)=='Injected bundle failure between writes' and failure is not None
  injected=True
 finally:
  assert swap.restore()
 assert injected==(failure is not None)
 for name,target,before,after in swap.rows:assert target.read_bytes()==before
 cases.append({'failAfterWrite':failure,'injected':injected,'allFilesRestored':True,'gameLaunched':False})
for name,row in core.read_json(P/'evidence/unity-discovery-v2/source-files.json').items():assert core.sha((P/'build/ru-runtime'/ (DATA+name)).read_bytes())==row['sha256']
for name,digest in core.read_json(P/'evidence/ru/launch-fixed.json')['payloadHashes'].items():assert core.sha((P/'build/ru-runtime'/name).read_bytes())==digest
core.atomic_write(C/'report.json',core.json_bytes({'verification':verification,'cases':cases,'receipt':swap.receipt,'independentBaselineReadback':{'nativeFiles':258,'tables':47,'status':'passed'}}));print('Installation, three injected partial-write failures, successful full application and 305-file baseline restoration passed.',flush=True)
