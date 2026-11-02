"""Coordinator checks of completed independent CLI reviews and request telemetry."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
from PIL import Image
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1]
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report_path=RUN/'completed-audits.json'
report=read(report_path) if report_path.exists() else {'locales':{},'notes':['Each model CLI is a fresh isolated language chat.','Cached input is a subset of input, reasoning a subset of output; neither is added twice.','No model call or descendant agent is launched by this auditor.']}
manifest=read(RUN/'manifest.json');output=ROOT/manifest['output'];route=read(ROOT/'evidence/site-screenshots-001/es/route.json')
for locale in manifest['jobs']:
 job=RUN/locale;p=job/'job.json'
 if not p.exists():continue
 j=read(p)
 if j['status'] not in ('finished','failed'):continue
 fingerprint=sha(p)
 if report['locales'].get(locale,{}).get('jobSha256')==fingerprint:continue
 row={'jobSha256':fingerprint,'jobStatus':j['status'],'sessionId':j.get('sessionId'),'model':j['model'],'reasoning':j['reasoning'],'usage':None,'usageComplete':False,'result':j.get('result'),'auditedAt':datetime.now(timezone.utc).isoformat()}
 sid=j.get('sessionId');images=0;usage={};seen_calls={}
 if sid and j.get('startedAt'):
  for journal in Path('/Users/antonkrutov/.codex/sessions/2026/10/25').glob('*'+sid+'*.jsonl'):
   for line in journal.open():
    e=json.loads(line);q=e.get('payload',{})
    if datetime.fromisoformat(e['timestamp'].replace('Z','+00:00')) < datetime.fromisoformat(j['startedAt']) or datetime.fromisoformat(e['timestamp'].replace('Z','+00:00')) > datetime.fromisoformat(j['endedAt']):continue
    if e.get('type')=='token_usage_record':usage[q['response_id']]=q['usage']
    if e.get('type')=='response_item' and q.get('type') in ('custom_tool_call','function_call'):
     seen_calls[q.get('call_id')]=q.get('name','')+' '+q.get('input',q.get('arguments',''))
    if e.get('type')=='response_item' and q.get('type') in ('custom_tool_call_output','function_call_output') and isinstance(q.get('output'),list):
     blocks=sum(isinstance(x,dict) and x.get('type') in ('input_image','image') for x in q['output'])
     if blocks:
      assert 'view_image' in seen_calls.get(q.get('call_id'),''),(locale,'Non-native review image source')
      images+=blocks
  if usage:row['usage']={k:sum(u.get(k,0) for u in usage.values()) for k in ['input_tokens','cached_input_tokens','output_tokens','total_tokens']}
  row['usageComplete']=bool(j.get('usage')) and bool(usage)
 row['actualReviewImageBlocks']=images
 if j['status']=='finished':
  result=read(job/'result.json');session=read(job/'capture/session.json');files=read(job/'capture/files.json');states=read(job/'capture/route-progress.json');actions=read(job/'capture/actions.json')
  assert not j['inheritedCoordinatorHistory']
  assert j['freshSession'] or (read(job/'assignment.json')['locale']==locale and j['sessionId']==read(job/'assignment.json')['sessionId'])
  assert result['result']=='pass' and result['automatedResult']=='pass' and result['visualReview']['status']=='pass',locale
  assert result['runtimeLocale']==result['publishingLocale']==locale
  assert session['gameStopped'] and session['restoration']=='passed' and session['protectedPreferencesUnchanged']
  assert len(session['files'])==79 and all(x['restoration']=='passed' for x in session['files'].values())
  assert session['audioSettings']=={'musicVol':0,'efxVol':0}
  assert [x['step'] for x in states]==list(range(85)) and all(x['delta']<14 for x in states)
  expected_actions=[(i,x['key']) for i,x in enumerate(route) if x['key']]
  assert [(x['step'],x['key']) for x in actions]==expected_actions and len(actions)==84
  assert all(x['receipt']['pid']==session['pid']==x['receipt']['foregroundPid'] for x in actions)
  if not j.get('nativeCaptureReused'):
   assert all(x['receipt']['eventSource']=='privateState' and x['receipt']['autorepeat']==0 and x['receipt']['modifierFlags']==0 and x['receipt']['privateKeyReleased'] and x['receipt']['postReleaseForegroundPid']==session['pid'] and x['receipt']['keyUpMonotonic']>x['receipt']['keyDownMonotonic'] for x in actions)
  expected={locale+'-'+x['save']+'.png' for x in route if x['save']}
  assert set(files)==set(result['files'])==expected and len(files)==12
  frames=result['visualReview']['perFrameFindings'];assert len(frames)==12 and {x['filename'] for x in frames}==expected and all(x['status']=='pass' for x in frames)
  assert images>=12,(locale,'Missing actual full-resolution image receipts')
  for name,data in files.items():
   assert sha(output/name)==data['sha256']==result['files'][name]['sha256'],name
   with Image.open(output/name) as im:im.load();assert im.format=='PNG' and im.size==(1280,776),name
  archive=ROOT/session['archivePath']
  assert sha(archive)==session['archiveSha256']
  row.update(coordinatorAudit='pass',resultSha256=sha(job/'result.json'),screenshots=12,restorationFiles=79,sourceArchiveSha256=session['archiveSha256'])
 report['locales'][locale]=row
 print(json.dumps({'locale':locale,**row},ensure_ascii=False))
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
