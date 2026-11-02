import json,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'data/games/helltaker'
locale=sys.argv[1]
notes=json.load(sys.stdin)
p=root/'locales'/f'{locale}.json'
data=json.loads(p.read_text());source=json.loads((root/'glossary.json').read_text())
assert list(data)==[x['id'] for x in source]
record={'locale':locale,'sourceRawSha256':hashlib.sha256((root/'glossary.json').read_bytes()).hexdigest(),'localeSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'reviewer':'author model; self-review, not independent','fields':['term','meaning'],'orderedIds':list(data),'entryDigests':{k:hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True).encode()).hexdigest() for k,v in data.items()},'editorialReadNotes':notes,'status':'passed','scope':'standalone glossary, standard localization','publication':'not-run'}
d=root/'review/locales';d.mkdir(exist_ok=True)
(d/f'{locale}.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
p=root/'locale-progress.json';s=json.loads(p.read_text());s['locales'][locale]['editorial']='passed; two complete author self-review layers, fidelity and native wording';s['locales'][locale]['sha256']=record['localeSha256'];s['locales'][locale]['reviewRecord']=f'review/locales/{locale}.json';p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
print(locale+': review recorded; structural parity verified.')
