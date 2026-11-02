"""Review all remaining frozen PNG sets with one global three-CLI limit."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,time,os,signal
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];LAST=ROOT/'evidence/screenshot-cli-2026-10-25-013';PYTHON=ROOT/'.venv-localization/bin/python'
read=lambda p:json.loads(p.read_text())
def now():return datetime.now(timezone.utc).isoformat()
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
with (RUN/'cross-run-review-claim.json').open('x') as f:json.dump({'pid':os.getpid(),'startedAt':now()},f)
q=read(RUN/'queue.json');previous=q['pid'];command=subprocess.check_output(['ps','-p',str(previous),'-o','command='],text=True);assert str(RUN/'review-only-manager.py') in command
os.kill(previous,signal.SIGTERM)
for _ in range(50):
 if subprocess.run(['ps','-p',str(previous),'-o','command='],stdout=subprocess.DEVNULL).returncode:break
 time.sleep(.1)
else:raise RuntimeError('Prior coordinator exit unverified')
q=read(RUN/'queue.json');write(RUN/'queue-before-cross-run-review.json',q);active={l:(RUN,None) for l in q['active']};pending=[(RUN,l) for l in q['pending']]+[(LAST,'sw'),(LAST,'he')];finished=list(q['finished']);failed=list(q.get('failed',[]))
for directory,l in pending:
 s=read(directory/l/'capture/session.json');assert s['gameStopped'] and s['restoration']=='passed' and read(directory/l/'assignment.json').get('reuseCapture')
write(RUN/'cross-run-review-handoff.json',{'previousCoordinatorPid':previous,'previousCoordinatorExited':True,'adoptedActive':list(active),'queued':[{ 'run':str(d.relative_to(ROOT)),'locale':l} for d,l in pending],'newModelConcurrency':3,'nativeConcurrency':0,'coordinatorPid':os.getpid()})
state={'status':'running','pid':os.getpid(),'startedAt':now(),'maxCliConcurrency':3,'maxNativeConcurrency':0,'policy':'Read-only review of complete frozen captures from run011 and013; no native launches, all previous requests adopted.'}
while active or pending:
 for l,(directory,p) in list(active.items()):
  path=directory/l/'job.json'
  if not path.exists():continue
  j=read(path)
  if j['status'] in ['finished','failed'] and (p is None or p.poll() is not None):
   finished.append(l);del active[l]
   if j['status']=='failed':failed.append(l)
 while pending and len(active)<3:
  directory,l=pending.pop(0)
  with (directory/l/'wrapper.log').open('x') as log:p=subprocess.Popen([str(PYTHON),str(directory/'review-only-queue.py'),'worker',l],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  active[l]=(directory,p)
 state.update(active=list(active),activeRuns={l:str(d.relative_to(ROOT)) for l,(d,p) in active.items()},pending=[l for d,l in pending],pendingRuns={l:str(d.relative_to(ROOT)) for d,l in pending},finished=finished,failed=failed,nativeActive=None,readyForReview=[],updatedAt=now(),stopReason=None,nativeStopPreserved=True);write(RUN/'queue.json',state);time.sleep(3)
state.update(status='finished' if not failed else 'review-complete-with-findings',endedAt=now());write(RUN/'queue.json',state)
