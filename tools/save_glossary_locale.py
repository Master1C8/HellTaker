import sys,json,hashlib,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'data/games/helltaker'
source=json.loads((root/'glossary.json').read_text())
locale=sys.argv[1]
allowed=[item['code'] for item in json.loads((root.parents[2]/'shared/site-locales.json').read_text())['locales'] if item['code'] != 'en']
assert locale in allowed
lines=[l for l in sys.stdin.read().splitlines() if l.strip()]
assert len(lines)==len(source),(locale,len(lines),len(source))
data={}
for e,line in zip(source,lines):
 term,meaning=line.split('|',1)
 assert term.strip() and meaning.strip()
 data[e['id']]={'term':term,'meaning':meaning}
directory=root/'locales';directory.mkdir(exist_ok=True)
(directory/f'{locale}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
bundle=root/'glossary-translations.json'
all_locales=json.loads(bundle.read_text()) if bundle.exists() else {}
all_locales[locale]=data
bundle.write_text(json.dumps(all_locales,ensure_ascii=False,indent=2)+'\n')
progress=root/'locale-progress.json'
state=json.loads(progress.read_text()) if progress.exists() else {'sourceRawSha256':hashlib.sha256((root/'glossary.json').read_bytes()).hexdigest(),'targetLocales':allowed,'nameDecision':'Owner chose to preserve character names as names in all locales; retain spelling or transcribe into local script. Meaningful names are not translated as ordinary nouns.','locales':{},'publication':'not-run; prohibited'}
state['locales'][locale]={'entries':len(data),'structural':'passed; exact source ID order','editorial':'draft authored and initially edited; final two-layer review pending','sha256':hashlib.sha256((directory/f'{locale}.json').read_bytes()).hexdigest()}
progress.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
print(f'{locale}: {len(data)} entries saved; source unchanged; not published.')
