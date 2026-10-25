"""Start the already-authorized remaining batch once the corrected pilot passes."""
from pathlib import Path
import json,subprocess,os,time
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1];PYTHON=ROOT/'.venv-localization/bin/python'
read=lambda p:json.loads(p.read_text())
def write(p,x):
 t=p.with_name(p.name+'.'+str(os.getpid())+'.tmp');t.write_text(json.dumps(x,indent=2)+'\n');os.replace(t,p)
assert not (RUN/'queue.json').exists() and not (RUN/'dispatch-batch.json').exists()
with (RUN/'batch-start-claim.json').open('x') as f:json.dump({'phase':'waiting-for-pilot','observerPid':os.getpid()},f)
while True:
 q=read(RUN/'pilot-queue.json')
 if q['status']!='running':break
 time.sleep(3)
if q['status']!='finished' or (RUN/'STOP').exists():
 write(RUN/'batch-start-claim.json',{'phase':'pilot-failed-no-batch','observerPid':os.getpid()});raise SystemExit(1)
for helper in ['audit-completed.py','audit-image-receipts.py']:
 subprocess.run([str(PYTHON),str(RUN/helper)],cwd=ROOT,check=True)
manifest=read(RUN/'manifest.json');pilot=manifest['pilotLocale']
assert read(RUN/'completed-audits.json')['locales'][pilot]['coordinatorAudit']=='pass'
assert read(RUN/'image-receipts.json')['locales'][pilot]['exactNativePngsReviewed']==12
with (RUN/'manager.log').open('x') as log:
 p=subprocess.Popen([str(PYTHON),str(RUN/'queue.py'),'manager'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
receipt={'phase':'launched','observerPid':os.getpid(),'managerPid':p.pid,'mode':'remaining13-after-corrected-vietnamese-acceptance'}
write(RUN/'dispatch-batch.json',receipt);write(RUN/'batch-start-claim.json',receipt)
path=ROOT/'evidence/screenshot-session-current.json';x=read(path);assert x['run']==str(RUN);x.update(status='remaining13-running',managerPid=p.pid,acceptedLocales=manifest['reused']+[pilot],acceptedScreenshots=12*(len(manifest['reused'])+1));x['vietnameseResourceCorrection']['nativeAcceptance']='passed12 requested Mac frames; not full-game acceptance';write(path,x)
print(json.dumps(receipt),flush=True)
