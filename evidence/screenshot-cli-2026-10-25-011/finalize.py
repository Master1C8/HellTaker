"""Verify every accepted exact PNG, then package the complete 30-language set."""
from pathlib import Path
import json,hashlib,zipfile,os
from PIL import Image
RUN=Path(__file__).resolve().parent
ROOT=RUN.parents[1]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=read(RUN/'manifest.json');output=ROOT/manifest['output']
locales=read(ROOT/'data/games/helltaker/locale-progress.json')['targetLocales']
route=read(ROOT/'evidence/site-screenshots-001/es/route.json')
suffixes=[r['save'] for r in route if r['save']]
assert len(locales)==30 and len(suffixes)==12
expected={l+'-'+s+'.png' for l in locales for s in suffixes}
actual={p.name for p in output.iterdir() if p.is_file() and not p.is_symlink()}
assert actual==expected,{'missing':sorted(expected-actual),'extra':sorted(actual-expected)}
assert all(p.is_file() and not p.is_symlink() and p.suffix=='.png' for p in output.iterdir())
legacy={'ja':ROOT/'evidence/screenshot-cli-2026-10-25-005/ja/result.json','zh':ROOT/'evidence/screenshot-cli-2026-10-25-001/zh/result.json','pt-BR':RUN/'pt-BR-adjudicated-result.json','ru':ROOT/'evidence/ru/additional-four-screenshots-001/combined-delivery.json','es':ROOT/'evidence/site-screenshots-001/es/review.json','es-419':ROOT/'evidence/screenshot-cli-2026-10-24-001/es-419/result.json'}
legacy.update({k:ROOT/v for k,v in {'de': 'evidence/screenshot-cli-2026-10-25-006/de/result.json', 'ko': 'evidence/screenshot-cli-2026-10-25-006/ko/result.json', 'fr': 'evidence/screenshot-cli-2026-10-25-006/fr/result.json', 'tr': 'evidence/screenshot-cli-2026-10-25-006/tr/result.json', 'pl': 'evidence/screenshot-cli-2026-10-25-006/pl/result.json', 'zh-TW': 'evidence/screenshot-cli-2026-10-25-006/zh-TW/result.json'}.items()})
legacy.update({k:ROOT/v for k,v in {}.items()})
legacy.update({k:ROOT/v for k,v in {'it': 'evidence/screenshot-cli-2026-10-25-008/it/result.json'}.items()})
legacy.update({k:ROOT/v for k,v in {'th': 'evidence/screenshot-cli-2026-10-25-009/th/result.json', 'id': 'evidence/screenshot-cli-2026-10-25-009/id/result.json', 'uk': 'evidence/screenshot-cli-2026-10-25-009/uk/result.json'}.items()})
legacy.update({k:ROOT/v for k,v in {}.items()})
accepted={};files={}
for locale in locales:
 p=legacy.get(locale,RUN/locale/'result.json');review=read(p)
 if locale not in legacy:
  assert review.get('result')=='pass',(locale,'visual acceptance did not pass')
  session=read(RUN/locale/'capture/session.json')
  assert session['gameStopped'] and session['restoration']=='passed'
  assert session['protectedPreferencesUnchanged'],(locale,'known save/audio preferences changed')
 rows=review.get('files',review.get('frames'))
 assert set(rows)=={locale+'-'+s+'.png' for s in suffixes},(locale,'accepted filename set differs')
 for name,row in rows.items():
  p=output/name;assert sha(p)==row['sha256'],(name,'hash mismatch')
  with Image.open(p) as im:
   im.load();assert im.format=='PNG' and im.size==(1280,776),(name,'invalid image format/dimensions')
  files[name]={'sha256':row['sha256'],'bytes':p.stat().st_size,'dimensions':[1280,776]}
 accepted[locale]={'count':12,'review':str(legacy.get(locale,RUN/locale/'result.json').relative_to(ROOT)),'result':'pass'}
archive=ROOT/'dist/Helltaker-30-languages-360-screenshots.zip'
assert not archive.exists(),'Existing delivery must be reconciled instead of overwritten'
temporary=archive.with_name('.'+archive.name+'.tmp')
assert not temporary.exists()
with zipfile.ZipFile(temporary,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name in sorted(expected):z.write(output/name,arcname=name)
with zipfile.ZipFile(temporary) as z:
 assert set(z.namelist())==expected and len(z.infolist())==360
 assert z.testzip() is None
 for name in z.namelist():assert hashlib.sha256(z.read(name)).hexdigest()==files[name]['sha256']
os.link(temporary,archive);temporary.unlink()
receipt={'result':'pass','game':'Helltaker / Examtaker','build':'6791993','locales':accepted,'count':360,'framesPerLocale':12,'nativeDimensions':[1280,776],'outputDirectory':str(output.relative_to(ROOT)),'archive':str(archive.relative_to(ROOT)),'archiveSha256':sha(archive),'archiveBytes':archive.stat().st_size,'files':files,'publication':'not-run; no upload/deployment authorized','scope':'Exact accepted native screenshots; no claim of full gameplay, Windows/platform or exhaustive save-file QA.'}
(RUN/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ['result','count','archive','archiveSha256','archiveBytes']}))
