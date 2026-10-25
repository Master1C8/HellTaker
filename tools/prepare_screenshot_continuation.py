"""Create an immutable continuation only after prior workers and native children exit."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('previous');ap.add_argument('next');ap.add_argument('--review-only');ap.add_argument('--resume-locale');ap.add_argument('--session')
 args=ap.parse_args();old=ROOT/'evidence'/args.previous;new=ROOT/'evidence'/args.next
 assert old.is_dir() and old.parent==new.parent and not new.exists()
 assert not (args.review_only and args.resume_locale)
 context_locale=args.review_only or args.resume_locale
 assert bool(context_locale)==bool(args.session)
 queues=[read(p) for p in [old/'pilot-queue.json',old/'queue.json'] if p.exists()]
 assert queues and all(q['status'] in ['finished','stopped-on-failure'] and not q.get('active') for q in queues)
 jobs=[read(p) for p in old.glob('*/job.json')]
 assert all(j['status'] in ['finished','failed'] for j in jobs)
 pids={q['pid'] for q in queues}
 for j in jobs:
  pids.update(j[k] for k in ['wrapperPid','runnerPid','nativeDriverPid','cliPid'] if j.get(k))
 for p in old.glob('*/capture/session.json'):
  s=read(p);assert s.get('gameStopped') and s.get('restoration')=='passed'
  if s.get('pid'):pids.add(s['pid'])
 for pid in sorted(pids):
  probe=subprocess.run(['ps','-p',str(pid),'-o','command='],text=True,capture_output=True)
  assert probe.returncode!=0, f'Prior PID {pid} remains; reconcile identity before continuing'
 manifest=read(old/'manifest.json');audit=read(old/'completed-audits.json')['locales']
 accepted=manifest['reused']+[l for l in manifest['jobs'] if audit.get(l,{}).get('coordinatorAudit')=='pass']
 assert len(accepted)==len(set(accepted))
 remaining=[l for l in manifest['jobs'] if l not in accepted]
 if context_locale:
  assert context_locale in remaining
  remaining.remove(context_locale);remaining.insert(0,context_locale)
  prior=read(old/context_locale/'job.json');assert prior['locale']==context_locale and prior['sessionId']==args.session
 if args.review_only:
  session=read(old/args.review_only/'capture/session.json')
  assert session['runtimeLocale']==args.review_only and session['status']=='captured-review-pending'
  files=read(old/args.review_only/'capture/files.json');assert len(files)==12
  for name,row in files.items():assert sha(ROOT/manifest['output']/name)==row['sha256']
 out=ROOT/'dist'/args.next.replace('screenshot-cli-','site-screenshots-cli-',1)
 assert not out.exists()
 suffixes=[r['save'] for r in read(ROOT/'evidence/site-screenshots-001/es/route.json') if r['save']]
 source_files=[ROOT/manifest['output']/(l+'-'+s+'.png') for l in accepted for s in suffixes]
 if args.review_only:source_files += [ROOT/manifest['output']/name for name in files]
 assert all(p.is_file() and not p.is_symlink() for p in source_files)
 new.mkdir();out.mkdir()
 for p in source_files:shutil.copyfile(p,out/p.name)
 copied=['capture-archives.json','capture-session.py','queue.py','native-driver.py','audit-completed.py','audit-image-receipts.py','finalize.py','meter-coordinator.py','summarize-usage.py','pilot-acceptance.json','pt-BR-adjudicated-result.json','window-inventory','probe_window_inventory.swift','start-configuration','probe_start_configuration.swift','guarded-key','guarded-key.swift']
 for name in copied:shutil.copy2(old/name,new/name)
 manifest.update(jobs=remaining,reused=accepted,output=str(out.relative_to(ROOT)),pilotLocale=remaining[0],contextRepair='Exact prior locale captures reused after verified restoration; fresh independent chats for other locales. Review output path is bound to this manifest.')
 write(new/'manifest.json',manifest)
 for locale in remaining:
  d=new/locale;d.mkdir()
  prompt=(old/locale/'prompt.txt').read_text().replace(str(old),str(new))
  prompt=re.sub(re.escape(str(ROOT))+'/dist/site-screenshots-cli-[0-9-]+',str(out),prompt)
  targets=re.findall(re.escape(str(ROOT))+'/dist/site-screenshots-cli-[0-9-]+',prompt)
  assert targets and set(targets)=={str(out)},(locale,'Review output path diverged')
  assignment={'locale':locale,'sessionId':None}
  if locale==context_locale:
   assignment['sessionId']=args.session
   prompt=prompt.replace('This is a fresh isolated language chat, with no inherited coordinator history.','Continue this same bounded language review chat; no coordinator history is inherited.')
  if locale==args.review_only:
   assignment.update(sessionId=args.session,reuseCapture=str((old/locale/'capture').relative_to(ROOT)))
   (d/'capture').symlink_to(os.path.relpath(old/locale/'capture',d),target_is_directory=True)
   prompt=prompt.replace('This is a fresh isolated language chat, with no inherited coordinator history.','Continue this same bounded language review chat; no coordinator history is inherited.')
   prompt+='\nCoordinator correction: the prior assignment named an obsolete final output directory. The correct exact final PNG directory is '+str(out)+'. Its12 files match the unchanged authoritative capture/files.json. Reopen each of these12 exact PNGs and report actual visual/metadata results. Preserve prior failure in its original run; do not recapture or modify PNGs.\n'
  (d/'prompt.txt').write_text(prompt);write(d/'assignment.json',assignment)
 # A review-only resume is this locale chat, never inherited coordinator history.
 p=new/'audit-completed.py';s=p.read_text();s=s.replace("assert j['freshSession'] or (locale=='de' and j['sessionId']=='01a17048-e629-72e1-bd28-71cf4d60f392')", "assert j['freshSession'] or (read(job/'assignment.json')['locale']==locale and j['sessionId']==read(job/'assignment.json')['sessionId'])")
 s=s.replace("assert j['freshSession'] or (j.get('nativeCaptureReused') and j['sessionId']==read(job/'assignment.json')['sessionId'])", "assert j['freshSession'] or (read(job/'assignment.json')['locale']==locale and j['sessionId']==read(job/'assignment.json')['sessionId'])")
 p.write_text(s)
 p=new/'finalize.py';s=p.read_text();add={l:str((old/l/'result.json').relative_to(ROOT)) for l in accepted if l not in read(old/'manifest.json')['reused']}
 s=s.replace('accepted={};files={}', 'legacy.update({k:ROOT/v for k,v in '+repr(add)+'.items()})\naccepted={};files={}')
 p.write_text(s)
 pins={name.replace(old.name,new.name):sha(ROOT/name.replace(old.name,new.name)) for name in read(old/'pins.json')}
 pins['tools/prepare_screenshot_continuation.py']=sha(Path(__file__))
 write(new/'pins.json',pins)
 write(new/'resume-accounting.json',{'previousRun':str(old.relative_to(ROOT)),'previousQueuesTerminal':True,'priorTaskPidsExited':sorted(pids),'acceptedReused':accepted,'acceptedImages':12*len(accepted),'reviewOnlyLocale':args.review_only,'resumedLocale':context_locale,'sameLocaleSessionId':args.session,'reviewPathsBoundToManifest':True,'priorEvidencePreserved':True})
 print(json.dumps({'run':str(new),'output':str(out),'acceptedImages':12*len(accepted),'jobs':remaining}))
if __name__=='__main__':main()
