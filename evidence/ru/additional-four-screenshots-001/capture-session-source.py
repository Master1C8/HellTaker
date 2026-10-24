import argparse,json,subprocess,time,zipfile,signal
def stop_requested(signum,frame): raise SystemExit("Task worker signal "+str(signum))
signal.signal(signal.SIGTERM,stop_requested)
from pathlib import Path
from helltaker_localization import core
from tools.composed_bundle_runtime import PreparedSwap
from tools.package_full_text_drafts import verify_locale_archive,DATA
ap=argparse.ArgumentParser();ap.add_argument('--allow-foreground',action='store_true');args=ap.parse_args();core.require(args.allow_foreground,'Explicit foreground authorization required before any mutation')
P=core.PROJECT;runtime=P/'build/ru-runtime';exe=runtime/'helltaker_osx.app/Contents/MacOS/Helltaker';out=P/'evidence/ru/additional-four-screenshots-001';photos=P/'dist/ru-additional-four-screenshots-001'
processes=subprocess.check_output(['ps','-axo','command='],text=True).splitlines();assert not any(p.startswith(str(exe)) for p in processes),'Preview already running'
assert not out.exists() and not photos.exists();out.mkdir(parents=True);photos.mkdir()
archive=P/'dist/helltaker-6791993-text-drafts-001/Helltaker-6791993-ru-text-draft.zip';idx=core.read_json(P/'evidence/full-text-draft-delivery-index-2026-10-24-001.json')['locales']['ru'];assert core.sha(archive.read_bytes())==idx['sha256'];manifest=verify_locale_archive(archive,idx['nativeCandidateSha256'],idx['editorialReceiptSha256'])
baseline=core.read_json(P/'evidence/ru/launch-fixed.json')['payloadHashes'];native=core.read_json(P/'evidence/unity-discovery-v2/source-files.json');payload={}
with zipfile.ZipFile(archive) as z:
 for name in manifest['files']:
  if name.startswith('payload/'):payload[name[8:]]=z.read(name)
expected={name:native[name[len(DATA):]]['sha256'] if name.startswith(DATA) else baseline[name] for name in payload};swap=PreparedSwap(runtime,out/'backup',payload,expected)
profile='(version 1)(allow default)(deny file-write*)(allow file-write* (literal '+json.dumps(str(out/'unity.log'))+'))(deny mach-lookup (global-name "com.apple.cfprefsd.agent") (global-name "com.apple.cfprefsd.daemon"))'
(out/'not-used-readonly-profile.sb').write_text(profile)
state={'sandboxed':False,'status':'prepared','runtimeLocale':'ru','publishingLocale':'ru','archiveSha256':idx['sha256'],'runtimeRoot':str(runtime),'screenshots':str(photos.relative_to(P)),'files':swap.receipt,'allowForeground':True,'ownerAuthorization':'Owner requested two post-puzzle demoness dialogues and two home-epilogue screenshots','captureMethod':'CUA native unannotated screenshots and visually guarded actions. Proven existing runner uses native fallback because Oculix cursor self-test conflicts with concurrent desktop activity; installed-game CUA binding was verified in prior turn.','saveProtection':'Normal UI quick-load and native Skip Puzzle (sets in-memory cheater flag) to reach post-level dialogue; no recruitment completion or settings edits. Record known persistent progress/audio before and after; no save editing or temporary plugin.','restoration':'pending'}
def record():core.atomic_write(out/'session.json',core.json_bytes(state))
proc=None;record()
try:
 swap.apply();state['installedPayloadVerified']=79
 with (out/'launcher.log').open('wb') as log:
  proc=subprocess.Popen([str(exe),'-show-screen-selector','0','-screen-fullscreen','0','-screen-width','1280','-screen-height','720','-logFile',str(out/'unity.log')],cwd=runtime,stdout=log,stderr=subprocess.STDOUT)
 state.update(status='running',pid=proc.pid);record();print('Preview running',proc.pid,flush=True)
 deadline=time.monotonic()+1500
 while not (out/'finish.json').exists():
  if proc.poll() is not None:raise RuntimeError('Preview exited: '+str(proc.returncode))
  if time.monotonic()>deadline:raise RuntimeError('Capture session deadline reached')
  time.sleep(.5)
 state['status']='capture finished'
except BaseException as error:
 state['status']='failed: '+str(error);raise
finally:
 if proc is not None and proc.poll() is None:
  proc.terminate()
  try:proc.wait(timeout=15)
  except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
 state['gameStopped']=proc is None or proc.poll() is not None;state['restoration']='passed' if swap.restore() else 'blocked';record();print('Session ended; restoration',state['restoration'],flush=True)
