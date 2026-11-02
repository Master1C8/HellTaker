from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,os
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python'
def write(p,x):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
state={'status':'running','pid':os.getpid(),'active':[],'nativeActive':None,'pending':['sw','he'],'finished':[],'stopReason':None,'modelRequestsStarted':0}
assert not (RUN/'queue.json').exists();write(RUN/'queue.json',state)
for locale in ['sw','he']:
 state.update(nativeActive=locale,pending=[l for l in state['pending'] if l!=locale]);write(RUN/'queue.json',state)
 with (RUN/locale/'native-prefetch.log').open('x') as log:p=subprocess.Popen([str(PYTHON),str(RUN/'native-prefetch.py'),locale],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 state['nativeWrapperPid']=p.pid;write(RUN/'queue.json',state)
 code=p.wait();j=json.loads((RUN/locale/'native-job.json').read_text())
 if code or j['status']!='captured-review-pending':state.update(status='stopped-on-failure',nativeActive=None,stopReason=j.get('error'));write(RUN/'queue.json',state);raise SystemExit(1)
 state['finished'].append(locale);state['nativeActive']=None;write(RUN/'queue.json',state)
state.update(status='finished',endedAt=datetime.now(timezone.utc).isoformat());write(RUN/'queue.json',state)
