"""Adopt a fully reviewed pilot whose CLI is still finalizing; never duplicate it."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,base64,os,signal,subprocess,time
from PIL import Image
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
manifest=read(RUN/'manifest.json');locale=manifest['pilotLocale'];d=RUN/locale;j=read(d/'job.json');r=read(d/'result.json');s=read(d/'capture/session.json');f=read(d/'capture/files.json');route=read(ROOT/'evidence/site-screenshots-001/es/route.json');states=read(d/'capture/route-progress.json');actions=read(d/'capture/actions.json')
assert j['status'] in ['running','finished'] and j['sessionId']==read(d/'assignment.json')['sessionId']
assert not j['inheritedCoordinatorHistory'] and r['result']==r['automatedResult']==r['visualReview']['status']=='pass'
assert r['runtimeLocale']==r['publishingLocale']==s['runtimeLocale']==locale
assert s['gameStopped'] and s['restoration']=='passed' and s['protectedPreferencesUnchanged']
assert len(s['files'])==79 and all(x['restoration']=='passed' for x in s['files'].values()) and s['audioSettings']=={'musicVol':0,'efxVol':0}
assert [x['step'] for x in states]==list(range(85)) and all(x['delta']<14 for x in states)
assert [(x['step'],x['key']) for x in actions]==[(i,x['key']) for i,x in enumerate(route) if x['key']] and len(actions)==84
assert all(x['receipt']['pid']==s['pid']==x['receipt']['foregroundPid']==x['receipt']['postReleaseForegroundPid'] and x['receipt']['privateKeyReleased'] and x['receipt']['eventSource']=='privateState' for x in actions)
expected={locale+'-'+x['save']+'.png' for x in route if x['save']};assert set(f)==set(r['files'])==expected and len(f)==12
assert {x['filename'] for x in r['visualReview']['perFrameFindings']}==expected and all(x['status']=='pass' for x in r['visualReview']['perFrameFindings'])
for name,row in f.items():
 p=ROOT/manifest['output']/name;assert sha(p)==row['sha256']==r['files'][name]['sha256']
 with Image.open(p) as im:im.load();assert im.format=='PNG' and im.size==(1280,776)
assert sha(ROOT/s['archivePath'])==s['archiveSha256']
expected_hashes={x['sha256'] for x in f.values()};seen=set();cutoff=datetime.now(timezone.utc);usage={}
for journal in Path('/Users/antonkrutov/.codex/sessions/2026/10/25').glob('*'+j['sessionId']+'*.jsonl'):
 for line in journal.open():
  e=json.loads(line);stamp=datetime.fromisoformat(e['timestamp'].replace('Z','+00:00'))
  if not datetime.fromisoformat(j['startedAt'])<=stamp<=cutoff:continue
  p=e.get('payload',{})
  if e.get('type')=='token_usage_record':usage[p['response_id']]=p['usage']
  output=p.get('output')
  if e.get('type')=='response_item' and isinstance(output,list):
   for b in output:
    if isinstance(b,dict) and b.get('type')=='input_image' and b.get('image_url','').startswith('data:image/png;base64,'):
     digest=hashlib.sha256(base64.b64decode(b['image_url'].split(',',1)[1],validate=True)).hexdigest()
     if digest in expected_hashes:seen.add(digest)
assert seen==expected_hashes
acceptance={'locale':locale,'result':'pass','resultSha256':sha(d/'result.json'),'exactNativePngsReviewed':12,'states':85,'guardedKeys':84,'restorationFiles':79,'sessionId':j['sessionId'],'cliStatusAtAcceptance':j['status'],'cliFinalizationPending':j['status']!='finished','cutoffUtc':cutoff.isoformat(),'usageComplete':False,'measuredCompletedRequestSubtotal':{k:sum(u.get(k,0) for u in usage.values()) for k in ['input_tokens','cached_input_tokens','output_tokens','total_tokens']},'scope':'All requested screenshot acceptance gates passed; CLI process/usage finalization remains separately tracked.'}
claim=read(RUN/'batch-start-claim.json')
if claim.get('phase')=='launched':print('Existing batch already launched; no duplicate');raise SystemExit
assert claim['phase']=='waiting-for-pilot'
observer=claim['observerPid'];command=subprocess.check_output(['ps','-p',str(observer),'-o','command='],text=True)
assert str(RUN/'after-pilot.py') in command
os.kill(observer,signal.SIGTERM)
for _ in range(50):
 if subprocess.run(['ps','-p',str(observer),'-o','command='],stdout=subprocess.DEVNULL).returncode:break
 time.sleep(.1)
else:raise RuntimeError('Prior observer exit unverified; no batch started')
if (RUN/'queue.json').exists():print('Prior observer won completion race; preserve existing batch');raise SystemExit
with (RUN/'accepted-pilot-adoption-claim.json').open('x') as fp:json.dump({'pid':os.getpid(),'startedAt':now()},fp)
write(RUN/'batch-start-claim-before-adoption.json',claim);write(RUN/'pilot-ready-acceptance.json',acceptance)
state={'status':'running','pid':os.getpid(),'startedAt':now(),'maxCliConcurrency':3,'maxNativeConcurrency':1,'policy':'Adopt the existing pilot CLI finalization; complete reviewed native capture is accepted independently. Track every worker without duplicate submission.'}
active={locale:None};pending=[x for x in manifest['jobs'] if not (RUN/x/'job.json').exists()];finished=[]
write(RUN/'dispatch-batch.json',{'phase':'adopted-reviewed-pilot','managerPid':os.getpid(),'adoptedWrapperPid':j['wrapperPid'],'adoptedCliPid':j['cliPid'],'sessionId':j['sessionId']});write(RUN/'batch-start-claim.json',{'phase':'adopted-reviewed-pilot','managerPid':os.getpid()})
p=ROOT/'evidence/screenshot-session-current.json';x=read(p);assert x['run']==str(RUN);x.update(status='remaining13-running-pilot-cli-finalizing',managerPid=os.getpid(),acceptedLocales=manifest['reused']+[locale],acceptedScreenshots=12*(len(manifest['reused'])+1));x['vietnameseResourceCorrection']['nativeAcceptance']='passed12 requested native Mac frames; CLI finalization separately tracked';write(p,x)
print(json.dumps(acceptance),flush=True)
while active or pending:
 for l,process in list(active.items()):
  job=RUN/l/'job.json'
  if not job.exists():continue
  status=read(job)['status']
  if status in ['finished','failed'] and (process is None or process.poll() is not None):
   finished.append(l);del active[l]
   if status!='finished' and not (RUN/'STOP').exists():write(RUN/'STOP',{'locale':l,'reason':'Worker failed'})
 native_busy=any(not (RUN/l/'capture/session.json').exists() or not read(RUN/l/'capture/session.json').get('gameStopped') or read(RUN/l/'capture/session.json').get('restoration')!='passed' for l in active)
 if pending and not native_busy and len(active)<3 and not (RUN/'STOP').exists():
  l=pending.pop(0)
  with (RUN/l/'wrapper.log').open('x') as log:active[l]=subprocess.Popen([str(PYTHON),str(RUN/'queue.py'),'worker',l],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 state.update(active=list(active),pending=pending,finished=finished,updatedAt=now(),stopReason=(RUN/'STOP').read_text() if (RUN/'STOP').exists() else None);write(RUN/'queue.json',state)
 if (RUN/'STOP').exists() and not active:state['status']='stopped-on-failure';write(RUN/'queue.json',state);raise SystemExit(1)
 time.sleep(3)
state.update(status='finished',endedAt=now());write(RUN/'queue.json',state)
