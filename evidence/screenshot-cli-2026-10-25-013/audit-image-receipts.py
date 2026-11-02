"""Verify accepted review inputs contain the exact delivered native PNG bytes."""
from pathlib import Path
from datetime import datetime
import base64, hashlib, json
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1]
read=lambda p:json.loads(p.read_text())
report_path=RUN/'image-receipts.json'
report=read(report_path) if report_path.exists() else {'locales':{},'scope':'Exact review input PNG bytes; native image receipts only, not a second semantic review.'}
for locale,row in read(RUN/'completed-audits.json')['locales'].items():
 if row.get('coordinatorAudit')!='pass':continue
 if report['locales'].get(locale,{}).get('resultSha256')==row['resultSha256']:continue
 job=read(RUN/locale/'job.json');result=read(RUN/locale/'result.json')
 expected={v['sha256']:k for k,v in result['files'].items()};observed=set();blocks=0
 for journal in Path('/Users/antonkrutov/.codex/sessions/2026/10/25').glob('*'+row['sessionId']+'*.jsonl'):
  for line in journal.open():
   e=json.loads(line);stamp=datetime.fromisoformat(e['timestamp'].replace('Z','+00:00'))
   if not datetime.fromisoformat(job['startedAt'])<=stamp<=datetime.fromisoformat(job['endedAt']):continue
   p=e.get('payload',{});output=p.get('output')
   if e.get('type')!='response_item' or not isinstance(output,list):continue
   for b in output:
    if not isinstance(b,dict) or b.get('type') not in ('input_image','image'):continue
    value=b.get('image_url','')
    assert value.startswith('data:image/png;base64,'),(locale,'Review input is not native PNG')
    digest=hashlib.sha256(base64.b64decode(value.split(',',1)[1],validate=True)).hexdigest()
    assert digest in expected,(locale,'Review input differs from accepted frames')
    observed.add(digest);blocks+=1
 assert observed==set(expected),(locale,'Not every accepted frame was viewed')
 report['locales'][locale]={'result':'pass','exactNativePngsReviewed':len(observed),'imageBlocks':blocks,'resultSha256':row['resultSha256']}
 print(json.dumps({'locale':locale,**report['locales'][locale]}))
report_path.write_text(json.dumps(report,indent=2)+'\n')
