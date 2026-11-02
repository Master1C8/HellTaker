"""Capture one authorized locale without starting an additional model request."""
from pathlib import Path
import json,subprocess,sys,time,os,hashlib
from datetime import datetime,timezone
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python';locale=sys.argv[1];job=RUN/locale
read=lambda p:json.loads(p.read_text())
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
def now():return datetime.now(timezone.utc).isoformat()
assert locale in read(RUN/'manifest.json')['jobs'] and not (job/'job.json').exists() and not (job/'native-job.json').exists() and not (job/'capture').exists()
state={'locale':locale,'status':'preparing','wrapperPid':os.getpid(),'startedAt':now(),'modelExecution':'not started; native-only phase'};write(job/'native-job.json',state);runner=None;driver=None
try:
 for name,digest in read(RUN/'pins.json').items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest, name
 if (RUN/'STOP').exists():raise RuntimeError('Batch stopped before native prefetch')
 subprocess.run([str(PYTHON),'-c','from tools.native_capture_preflight import require_interactive_console; require_interactive_console()'],cwd=ROOT,check=True)
 for key in ['musicVol','efxVol']:subprocess.run(['defaults','write','com.Company.ProductName',key,'-int','0'],check=True)
 with (job/'native.log').open('x') as log:runner=subprocess.Popen([str(PYTHON),str(RUN/'capture-session.py'),locale,'--run',str(job/'capture'),'--allow-foreground'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 state.update(status='native-starting',runnerPid=runner.pid);write(job/'native-job.json',state);deadline=time.monotonic()+45
 while True:
  p=job/'capture/session.json'
  if p.exists() and read(p).get('status')=='running':break
  if runner.poll() is not None:raise RuntimeError('Native preflight exited; inspect native.log')
  if time.monotonic()>deadline:raise RuntimeError('Native initialization deadline')
  time.sleep(.25)
 with (job/'native-driver.log').open('x') as log:
  driver=subprocess.Popen([str(PYTHON),str(RUN/'native-driver.py'),locale,'--allow-foreground'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
  state.update(status='capturing-native',nativeDriverPid=driver.pid);write(job/'native-job.json',state)
  code=driver.wait(timeout=600)
 if code:raise RuntimeError('Native route failed; inspect capture/failure.json')
 runner.wait(timeout=25);s=read(job/'capture/session.json');f=read(job/'capture/files.json');a=read(job/'capture/actions.json')
 assert s['status']=='captured-review-pending' and s['restoration']=='passed' and s['gameStopped'] and s['protectedPreferencesUnchanged'] and len(f)==12
 assert len(a)==84 and all(x['receipt']['privateKeyReleased'] and x['receipt']['pid']==s['pid']==x['receipt']['postReleaseForegroundPid'] for x in a)
 assignment=read(job/'assignment.json');assignment['reuseCapture']=str((job/'capture').relative_to(ROOT));assignment['nativePrefetchedWithinRun']=True;write(job/'assignment.json',assignment)
 state.update(status='captured-review-pending',endedAt=now(),gameStopped=True,restoration='passed',frames=12);write(job/'native-job.json',state)
except BaseException as error:
 state.update(status='failed',error=str(error),endedAt=now());write(job/'native-job.json',state)
 if not (RUN/'STOP').exists():write(RUN/'STOP',{'locale':locale,'reason':str(error),'stage':'native-prefetch'})
 if runner is not None and runner.poll() is None:
  p=job/'capture/finish.json'
  if not p.exists():write(p,{'status':'failed','error':str(error)})
 if driver is not None and driver.poll() is None:
  try:driver.wait(timeout=25)
  except subprocess.TimeoutExpired:state['cleanupError']='Native driver still live; preserve exact PID, no duplicate launch'
 if runner is not None and runner.poll() is None:
  try:runner.wait(timeout=25)
  except subprocess.TimeoutExpired:state['cleanupError']='Capture owner still live; preserve exact PID, no duplicate launch'
 if (job/'capture/session.json').exists():
  s=read(job/'capture/session.json');state.update(gameStopped=s.get('gameStopped'),restoration=s.get('restoration'))
 write(job/'native-job.json',state);raise
print(json.dumps(state),flush=True)
