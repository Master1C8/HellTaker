"""Continue read-only review of complete captures after a separate native failure."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,os,signal,time
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python'
read=lambda p:json.loads(p.read_text())
def now():return datetime.now(timezone.utc).isoformat()
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
with (RUN/'review-only-manager-claim.json').open('x') as f:json.dump({'pid':os.getpid()},f)
q=read(RUN/'queue.json');previous=q['pid'];assert q.get('nativeActive') is None
command=subprocess.check_output(['ps','-p',str(previous),'-o','command='],text=True);assert str(RUN/'prefetch-manager.py') in command
os.kill(previous,signal.SIGTERM)
for _ in range(50):
 if subprocess.run(['ps','-p',str(previous),'-o','command='],stdout=subprocess.DEVNULL).returncode:break
 time.sleep(.1)
else:raise RuntimeError('Previous coordinator exit unverified')
q=read(RUN/'queue.json');write(RUN/'queue-before-read-only-review.json',q);active={l:None for l in q['active']};pending=list(q['readyForReview']);finished=list(q['finished']);failed=[]
for l in pending:
 s=read(RUN/l/'capture/session.json');assert s['gameStopped'] and s['restoration']=='passed' and read(RUN/l/'assignment.json').get('reuseCapture')
state={'status':'running','pid':os.getpid(),'startedAt':now(),'maxCliConcurrency':3,'maxNativeConcurrency':0,'policy':'Read-only review of already captured/restored sets; native STOP remains preserved. No game launch or new native work.'}
while active or pending:
 for l,p in list(active.items()):
  path=RUN/l/'job.json'
  if not path.exists():continue
  j=read(path)
  if j['status'] in ['finished','failed'] and (p is None or p.poll() is not None):
   finished.append(l);del active[l]
   if j['status']=='failed':failed.append(l)
 while pending and len(active)<3:
  l=pending.pop(0)
  with (RUN/l/'wrapper.log').open('x') as log:active[l]=subprocess.Popen([str(PYTHON),str(RUN/'review-only-queue.py'),'worker',l],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 state.update(active=list(active),pending=pending,finished=finished,failed=failed,nativeActive=None,readyForReview=[],updatedAt=now(),stopReason=None,nativeStopPreserved=True);write(RUN/'queue.json',state);time.sleep(3)
state.update(status='finished' if not failed else 'review-complete-with-findings',endedAt=now());write(RUN/'queue.json',state)
