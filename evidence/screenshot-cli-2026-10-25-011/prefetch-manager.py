"""One native capture plus at most three independent language CLI reviews."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,time,os,signal
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python'
read=lambda p:json.loads(p.read_text())
def now():return datetime.now(timezone.utc).isoformat()
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
with (RUN/'prefetch-manager-claim.json').open('x') as f:json.dump({'pid':os.getpid(),'startedAt':now()},f)
q=read(RUN/'queue.json');previous=q['pid'];command=subprocess.check_output(['ps','-p',str(previous),'-o','command='],text=True)
assert str(RUN/'continue-accepted-pilot.py') in command and q['status']=='running' and not (RUN/'STOP').exists()
for locale in q['active']:
 s=read(RUN/locale/'capture/session.json');assert s['gameStopped'] and s['restoration']=='passed'
os.kill(previous,signal.SIGTERM)
for _ in range(50):
 if subprocess.run(['ps','-p',str(previous),'-o','command='],stdout=subprocess.DEVNULL).returncode:break
 time.sleep(.1)
else:raise RuntimeError('Prior coordinator exit unverified; no replacement started')
q=read(RUN/'queue.json');write(RUN/'queue-before-prefetch.json',q)
manifest=read(RUN/'manifest.json');reviewing={l:None for l in q['active']};finished=list(q['finished']);pending=[l for l in manifest['jobs'] if not (RUN/l/'job.json').exists()];ready=[];native=None
assert all(not (RUN/l/'capture').exists() and not (RUN/l/'native-job.json').exists() for l in pending)
write(RUN/'prefetch-handoff.json',{'previousCoordinatorPid':previous,'previousCoordinatorExited':True,'adoptedReviews':{l:{k:read(RUN/l/'job.json').get(k) for k in ['wrapperPid','cliPid','sessionId']} for l in reviewing},'newCoordinatorPid':os.getpid(),'nativeConcurrency':1,'modelConcurrency':3,'pendingCaptures':pending})
state={'status':'running','pid':os.getpid(),'startedAt':now(),'maxCliConcurrency':3,'maxNativeConcurrency':1,'policy':'Native-only capture proceeds while up to3 existing/new language CLI reviews finalize. Review jobs reuse exact already-restored captures; no duplicate model or native submission.'}
while reviewing or pending or ready or native:
 for locale,process in list(reviewing.items()):
  p=RUN/locale/'job.json'
  if not p.exists():continue
  j=read(p)
  if j['status'] in ['finished','failed'] and (process is None or process.poll() is not None):
   finished.append(locale);del reviewing[locale]
   if j['status']!='finished' and not (RUN/'STOP').exists():write(RUN/'STOP',{'locale':locale,'reason':'Review worker failed'})
 if native and native[1].poll() is not None:
  locale,process=native;n=read(RUN/locale/'native-job.json')
  if process.returncode==0 and n['status']=='captured-review-pending':ready.append(locale)
  elif not (RUN/'STOP').exists():write(RUN/'STOP',{'locale':locale,'reason':'Native prefetch failed'})
  native=None
 if not (RUN/'STOP').exists():
  while ready and len(reviewing)<3:
   locale=ready.pop(0)
   with (RUN/locale/'wrapper.log').open('x') as log:reviewing[locale]=subprocess.Popen([str(PYTHON),str(RUN/'queue.py'),'worker',locale],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  if pending and native is None:
   locale=pending.pop(0)
   with (RUN/locale/'native-prefetch.log').open('x') as log:p=subprocess.Popen([str(PYTHON),str(RUN/'native-prefetch.py'),locale],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
   native=(locale,p)
 state.update(active=list(reviewing),nativeActive=native[0] if native else None,readyForReview=ready,pending=pending,finished=finished,updatedAt=now(),stopReason=(RUN/'STOP').read_text() if (RUN/'STOP').exists() else None);write(RUN/'queue.json',state)
 if (RUN/'STOP').exists() and not reviewing and native is None:state['status']='stopped-on-failure';write(RUN/'queue.json',state);raise SystemExit(1)
 time.sleep(3)
state.update(status='finished',endedAt=now());write(RUN/'queue.json',state)
