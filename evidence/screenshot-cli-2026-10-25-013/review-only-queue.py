"""Immutable per-language CLI capture/review queue with no waiting model jobs."""
from pathlib import Path
import subprocess,sys,os,json,time,hashlib,shutil
from datetime import datetime,timezone
RUN=Path(__file__).resolve().parent
ROOT=RUN.parents[1]
PYTHON=ROOT/'.venv-localization/bin/python'

def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(p.read_text())
def write(p,d):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');os.replace(t,p)
def stop(reason):
 try:
  with (RUN/'STOP').open('x') as f:f.write(reason+'\n')
 except FileExistsError:pass

def worker(locale):
 job=RUN/locale;receipt=job/'job.json'
 if receipt.exists():raise RuntimeError('Existing submission needs reconciliation')
 assignment=read(job/'assignment.json')
 assert assignment.get('reuseCapture'), 'Read-only worker requires a complete existing capture'
 state=dict(locale=locale,status='preparing',wrapperPid=os.getpid(),createdAt=now(),sessionId=assignment.get('sessionId'),freshSession=not bool(assignment.get('sessionId')),inheritedCoordinatorHistory=False,model='gpt-6-sol',reasoning='high',usage=None)
 write(receipt,state)
 runner=None;cli=None
 try:
  for name,digest in read(RUN/'pins.json').items():
   if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise RuntimeError('Execution version changed: '+name)
  if (RUN/'STOP').exists() and not assignment.get('reuseCapture'):raise RuntimeError('Queue stopped before native launch')
  if assignment.get('reuseCapture'):
   captured=read(job/'capture/session.json')
   if captured.get('status')!='captured-review-pending' or captured.get('runtimeLocale')!=locale or captured.get('restoration')!='passed' or not captured.get('gameStopped') or not captured.get('protectedPreferencesUnchanged'):raise RuntimeError('Reused capture is not complete/restored')
   files=read(job/'capture/files.json')
   if len(files)!=12:raise RuntimeError('Reused capture requires all12 originals')
   for name,row in files.items():
    if hashlib.sha256((ROOT/read(RUN/'manifest.json')['output']/name).read_bytes()).hexdigest()!=row['sha256']:raise RuntimeError('Reused PNG fingerprint differs')
   state.update(nativeCaptureReused=True,reusedCapture=assignment['reuseCapture']);write(receipt,state)
  else:
   subprocess.run([str(PYTHON),'-c','import UnityPy, PIL, tools.capture_locale_session; from tools.native_capture_preflight import require_interactive_console; require_interactive_console()'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
   for key in ['musicVol','efxVol']:
    subprocess.run(['defaults','write','com.Company.ProductName',key,'-int','0'],check=True)
   with (job/'native.log').open('x') as log:
    runner=subprocess.Popen([str(PYTHON),str(RUN/'capture-session.py'),locale,'--run',str(job/'capture'),'--allow-foreground'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
   state.update(status='native-starting',runnerPid=runner.pid);write(receipt,state)
   deadline=time.monotonic()+45
   while True:
    session=job/'capture/session.json'
    if session.exists() and read(session).get('status')=='running':break
    if runner.poll() is not None:raise RuntimeError('Native preflight failed; see native.log')
    if time.monotonic()>deadline:raise RuntimeError('Native initialization deadline')
    time.sleep(.25)
   with (job/'native-driver.log').open('x') as log:
    native=subprocess.Popen([str(PYTHON),str(RUN/'native-driver.py'),locale,'--allow-foreground'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    state.update(status='capturing-native',nativeDriverPid=native.pid);write(receipt,state)
    native_code=native.wait(timeout=600)
   if native_code!=0:raise RuntimeError('Native route failed; inspect native-driver.log and capture/failure.json')
   runner.wait(timeout=25)
   captured=read(job/'capture/session.json')
   if captured.get('status')!='captured-review-pending' or captured.get('restoration')!='passed' or not captured.get('gameStopped'):raise RuntimeError('Native capture/restore gate did not pass')
   if not captured.get('protectedPreferencesUnchanged'):raise RuntimeError('Protected known progress/audio preferences changed')
  state.update(status='review-starting');write(receipt,state)
  args=[shutil.which('codex'),'--no-daemon','-a','never','-s','danger-full-access','-c','model_provider="openai-http-capture"','-c','model_providers.openai-http-capture.name="OpenAI HTTP screenshots"','-c','model_providers.openai-http-capture.requires_openai_auth=true','-c','model_providers.openai-http-capture.supports_websockets=false','exec']
  if assignment.get('sessionId'):args+=['resume']
  else:args+=['-C',str(ROOT)]
  args+=['--disable','multi_agent','-m','gpt-6-sol','-c','model_reasoning_effort="high"','--json','--output-last-message',str(job/'final.txt')]
  if assignment.get('sessionId'):args+=[assignment['sessionId']]
  args+=['-']
  env=os.environ.copy()
  for name in ['CODEX_THREAD_ID','CODEX_PARENT_THREAD_ID']:env.pop(name,None)
  with (job/'stderr.log').open('x') as err,(job/'events.jsonl').open('x') as events:
   cli=subprocess.Popen(args,cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True)
   state.update(status='running',cliPid=cli.pid,startedAt=now());write(receipt,state)
   cli.stdin.write((job/'prompt.txt').read_text());cli.stdin.close()
   for line in cli.stdout:
    try:event=json.loads(line)
    except ValueError:event={'type':'non-json-output','text':line.rstrip()}
    if event.get('item',{}).get('type')=='reasoning':event['item']={'type':'reasoning','content':'[Reasoning omitted from operational log]'}
    events.write(json.dumps(event,ensure_ascii=False)+'\n');events.flush()
    if event.get('type')=='thread.started':state['sessionId']=event.get('thread_id');write(receipt,state)
    if event.get('type')=='turn.completed':state['usage']=event.get('usage');write(receipt,state)
   code=cli.wait()
  result=read(job/'result.json') if (job/'result.json').exists() else {}
  session=read(job/'capture/session.json')
  if code!=0:raise RuntimeError('CLI failed with code '+str(code)+'; capture request reconciled in finally')
  if result.get('result')!='pass':raise RuntimeError('Locale visual acceptance did not pass')
  if session.get('restoration')!='passed' or not session.get('gameStopped'):raise RuntimeError('Preview restoration not verified')
  if len(result.get('files',{}))!=12:raise RuntimeError('Expected twelve reviewed PNGs')
  for name,row in result['files'].items():
   path=ROOT/read(RUN/'manifest.json')['output']/name
   if not name.startswith(locale+'-') or hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:raise RuntimeError('Accepted screenshot fingerprint mismatch')
  state.update(status='finished',result='pass',endedAt=now());write(receipt,state)
 except BaseException as error:
  state.update(status='failed',error=str(error),endedAt=now());write(receipt,state);stop(locale+': '+str(error))
 finally:
  if runner is not None and runner.poll() is None:
   finish=job/'capture/finish.json'
   if not finish.exists():write(finish,{'status':'failed','error':state.get('error','CLI ended before capture completion')})
   try:runner.wait(timeout=25)
   except subprocess.TimeoutExpired:
    state['cleanupError']='Capture owner still live; preserve exact PID and inspect, no duplicate launch';stop(locale+': '+state['cleanupError'])
  if (job/'capture/session.json').exists():
   s=read(job/'capture/session.json');state.update(gameStopped=s.get('gameStopped'),restoration=s.get('restoration'))
  write(receipt,state)
 return 0 if state['status']=='finished' else 1

def manager(pilot=False):
 if not (RUN/'pilot-acceptance.json').exists():raise RuntimeError('Prior representative locale must pass complete individual visual review before batch')
 pilot_receipt=read(RUN/'pilot-acceptance.json')
 if pilot_receipt.get('result')!='pass' or pilot_receipt.get('visualReview',{}).get('status')!='pass' or len(pilot_receipt.get('files',{}))!=12:raise RuntimeError('Representative visual gate incomplete')
 if not pilot:
  if not (RUN/read(RUN/'manifest.json')['pilotLocale']/'job.json').exists() or read(RUN/read(RUN/'manifest.json')['pilotLocale']/'job.json').get('status')!='finished' or read(RUN/read(RUN/'manifest.json')['pilotLocale']/'result.json').get('result')!='pass':raise RuntimeError('Clarified German review pilot must pass native capture and full visual review before batch')
 receipt=RUN/('pilot-queue.json' if pilot else 'queue.json')
 if receipt.exists():raise RuntimeError('Existing coordinator needs reconciliation')
 pending=read(RUN/'manifest.json')['jobs'][:1] if pilot else [x for x in read(RUN/'manifest.json')['jobs'] if not (RUN/x/'job.json').exists()]
 active={};finished=[];state={'status':'running','pid':os.getpid(),'startedAt':now(),'maxCliConcurrency':3,'maxNativeConcurrency':1,'policy':'Launch a next language only after the previous capture was stopped and restored; prior CLI may continue image review.'}
 write(receipt,{**state,'active':[],'pending':pending,'finished':[]})
 while active or pending:
  for locale,p in list(active.items()):
   if p.poll() is not None:
    finished.append(locale);del active[locale]
    receipt_path=RUN/locale/'job.json'
    if not receipt_path.exists() or read(receipt_path)['status']!='finished':stop(locale+': failed worker')
  native_busy=False
  for locale in active:
   p=RUN/locale/'capture/session.json'
   if not p.exists() or read(p).get('restoration')!='passed' or not read(p).get('gameStopped'):native_busy=True
  if pending and not native_busy and len(active)<3 and not (RUN/'STOP').exists():
   locale=pending.pop(0)
   with (RUN/locale/'wrapper.log').open('x') as log:active[locale]=subprocess.Popen([str(PYTHON),str(Path(__file__).resolve()),'worker',locale],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
  state.update(active=list(active),pending=pending,finished=finished,updatedAt=now(),stopReason=(RUN/'STOP').read_text() if (RUN/'STOP').exists() else None)
  if (RUN/'STOP').exists() and not active:state['status']='stopped-on-failure';write(receipt,state);return 1
  write(receipt,state);time.sleep(3)
 state.update(status='finished',endedAt=now());write(receipt,state);return 0

if __name__=='__main__':
 if sys.argv[1]=='worker':raise SystemExit(worker(sys.argv[2]))
 if sys.argv[1]=='pilot':raise SystemExit(manager(True))
 if sys.argv[1]=='manager':raise SystemExit(manager())
 raise SystemExit('Unknown operation')
