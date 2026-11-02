"""Project-native guarded window capture, adapted from renderer probe CLI.

Uses the existing exact-PID native configuration/key/window helpers. Foreground
permission is mandatory. No browser, CUA bridge, generic desktop target or save edit.
"""
import argparse,json,subprocess,time,os,hashlib,shutil,sys
from pathlib import Path
from PIL import Image,ImageChops
RUN=Path(__file__).resolve().parent;ROOT=RUN.parents[1]
sys.path.insert(0,str(ROOT))
from tools.screenshot_examtaker_readiness import phase_i_readiness
from tools.screenshot_chapter_readiness import chapter_readiness
from tools.screenshot_startup import startup_window, wait_startup_window
from tools.screenshot_dialogue_readiness import DIALOGUE_STEPS, ReadinessLatch, advance_ready, dialogue_readiness, identity_crops
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def delta(a,b,crops):
 if a.size!=b.size:return float('inf')
 worst=0
 for x,y,w,h in crops:
  patch=ImageChops.difference(a,b).crop((x,y,x+w,y+h));pixels=patch.load();total=0;count=0
  for yy in range(0,h,2):
   for xx in range(0,w,2):total+=sum(pixels[xx,yy]);count+=3
  worst=max(worst,total/count)
 return worst

def position(a,b,crop):
 if a.size!=b.size:return False
 def stats(im):
  x,y,w,h=crop;pix=im.load();n=sx=sy=0
  for yy in range(y,y+h):
   for xx in range(x,x+w):
    r,g,bl=pix[xx,yy]
    if r>90 and r>g*1.6 and r>bl*1.3:n+=1;sx+=xx;sy+=yy
  return n,sx/n if n else 0,sy/n if n else 0
 n,x,y=stats(a);m,u,v=stats(b)
 return n>100 and m>100 and .65<n/m<1.5 and abs(x-u)<6 and abs(y-v)<6

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('locale');ap.add_argument('--allow-foreground',action='store_true');args=ap.parse_args()
 if not args.allow_foreground:raise SystemExit('Explicit foreground permission required before output, capture or input')
 locale=args.locale;manifest=read(RUN/'manifest.json')
 if locale not in manifest['jobs']:raise RuntimeError('Unknown capture locale')
 job=RUN/locale/'capture';output=ROOT/manifest['output'];session=read(job/'session.json');pid=session['pid']
 if session['status']!='running' or session['runtimeLocale']!=locale:raise RuntimeError('Not the owned live locale session')
 exe=str(ROOT/'build/ru-runtime/helltaker_osx.app/Contents/MacOS/Helltaker')
 def live():
  if (RUN/'STOP').exists():raise RuntimeError('Batch stop requested; restore owned native session')
  state=read(job/'session.json')
  if state['status']!='running' or state['pid']!=pid:raise RuntimeError('Native session ownership changed')
  os.kill(pid,0)
  actual=subprocess.check_output(['ps','-p',str(pid),'-o','command='],text=True).strip()
  if not actual.startswith(exe):raise RuntimeError('Unexpected native executable')
 def windows():
  live();return json.loads(subprocess.check_output([str(RUN/'window-inventory'),str(pid)],text=True,timeout=10))
 def capture(path):
  matches=[w for w in windows() if w.get('kCGWindowName')=='Helltaker' and w.get('kCGWindowLayer')==0 and w.get('kCGWindowBounds',{}).get('Width',0)>100]
  if len(matches)!=1:raise RuntimeError('Expected one exact task-owned game window, not configuration')
  subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(matches[0]['kCGWindowNumber']),str(path)],check=True,timeout=15)
  live()
  with Image.open(path) as im:im.load();image=im.convert('RGB')
  if image.size!=(1280,776):raise RuntimeError('Native viewport mismatch: '+str(image.size))
  return image,matches[0]
 route=read(ROOT/'evidence/site-screenshots-001/es/route.json');assert len(route)==85 and sum(bool(r['save']) for r in route)==12
 refs=[]
 for i in range(85):
  with Image.open(ROOT/f'evidence/site-screenshots-001/es-419/step-{i:03}.jpg') as im:im.load();refs.append(im.convert('RGB'))
 files={};progress=[];actions=[];started=time.monotonic()
 try:
  observed=windows()
  write(job/'startup-initial-windows.json',observed)
  # The existing launcher waits for AppKit registration and activates only the
  # verified owned PID. Its Play click still requires a unique observed AX
  # control/native configuration window, including when initial inventory is empty.
  if startup_window(observed,pid)!='Helltaker':
   with (job/'configuration-start.log').open('x') as log:subprocess.run([str(RUN/'start-configuration'),str(pid)],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=50)
  startup=wait_startup_window(windows,pid,lambda rows:write(job/'startup-observations.json',rows))
  if startup!='Helltaker':raise RuntimeError('Expected native game window after guarded startup')
  # Settling follows the final initial activation, never precedes it.
  time.sleep(1)
  for i,r in enumerate(route):
   live();path=job/f'step-{i:03}.png';deadline=time.monotonic()+12;attempts=0;score=float('inf');window=None
   latch=ReadinessLatch()
   while True:
    image,window=capture(path);attempts+=1
    walk=65<=i<=69 or 78<=i<=80
    score=0 if walk and position(image,refs[i],r['crops'][0]) else (float('inf') if walk else delta(image,refs[i],r['crops']))
    if i==23:
     puzzle=phase_i_readiness(image,refs[i],delta(image,refs[i],r['crops'][:1]))
     write(job/f'puzzle-{i:03}.json',puzzle)
     score=puzzle['counterDelta'] if puzzle['ready'] else float('inf')
    readiness=dialogue_readiness(image) if i in DIALOGUE_STEPS else None
    identity_score=delta(image,refs[i],identity_crops(r['crops'])) if readiness is not None else score
    chapter=chapter_readiness(image,i)
    state_readiness=chapter if chapter is not None else readiness
    write(job/f'probe-{i:03}.json',{'step':i,'attempts':attempts,'delta':score,'identityDelta':identity_score,'dialogueReadiness':readiness,'chapterReadiness':chapter,'latchSince':latch.since})
    ready=advance_ready(score,identity_score,state_readiness,latch,time.monotonic())
    if ready:break
    if time.monotonic()>=deadline:raise RuntimeError(f'Semantic guard {i} {r["state"]} delta {score}; dialogueReadiness {readiness}; chapterReadiness {chapter}')
    time.sleep(.1)
   if r['save']:
    shutil.copyfile(path,job/f'step-{i:03}-ready.png')
    time.sleep(.8)
    image,window=capture(path)
    score=0 if walk and position(image,refs[i],r['crops'][0]) else (float('inf') if walk else delta(image,refs[i],r['crops']))
    if i==23:
     puzzle=phase_i_readiness(image,refs[i],delta(image,refs[i],r['crops'][:1]))
     write(job/f'puzzle-{i:03}.json',puzzle)
     score=puzzle['counterDelta'] if puzzle['ready'] else float('inf')
    readiness=dialogue_readiness(image) if i in DIALOGUE_STEPS else None
    chapter=chapter_readiness(image,i)
    write(job/f'settled-{i:03}.json',{'step':i,'delta':score,'dialogueReadiness':readiness,'chapterReadiness':chapter})
    state_readiness=chapter if chapter is not None else readiness
    if not score<14 or (state_readiness is not None and not state_readiness['ready']):raise RuntimeError('Saved-frame state/readiness changed while settling')
    name=locale+'-'+r['save']+'.png';destination=output/name
    if destination.exists():raise RuntimeError('Refuse screenshot overwrite: '+name)
    shutil.copyfile(path,destination)
    files[name]={'sha256':digest(destination),'dimensions':[1280,776],'step':i}
    write(job/'files.json',files);print(json.dumps({'locale':locale,'saved':name,'frames':len(files),'step':i}),flush=True)
   progress.append({'step':i,'state':r['state'],'delta':score,'identityDelta':identity_score,'dialogueReadiness':readiness,'chapterReadiness':chapter,'attempts':attempts,'saved':r['save'],'windowId':window['kCGWindowNumber'],'elapsedSeconds':round(time.monotonic()-started,3)})
   write(job/'route-progress.json',progress)
   if r['key']:
    state_key={'Return':'review-return','Escape':'review-escape','Down':'review-down','Up':'review-up','Right':'review-right','Left':'chapter-strip-left'}[r['key']]
    guard=job/f'guard-{i:03}.json';write(guard,{'status':'passed','pid':pid,'stateKey':state_key,'step':i,'frameSha256':digest(path),'dialogueReadiness':readiness,'windowId':window['kCGWindowNumber']})
    live();result=subprocess.run([str(RUN/'guarded-key'),str(pid),str(guard)],text=True,capture_output=True,timeout=10)
    if result.returncode:raise RuntimeError('Native foreground/key guard: '+result.stderr[-1200:])
    actions.append({'step':i,'key':r['key'],'receipt':json.loads(result.stdout)})
    write(job/'actions.json',actions)
    time.sleep(.55)
  if len(files)!=12:raise RuntimeError('Missing native PNGs')
  write(job/'capture-method.json',{'method':'Existing project native-window backend adapted to guarded screenshot route','source':'tools/run_guarded_renderer_probe.py, tools/probe_window_inventory.swift, tools/probe_start_configuration.swift, tools/screenshot_guarded_key_window_wait.swift','reason':'Oculix cursor incompatibility already verified; standalone CLI CUA continuation repeatedly disconnected, so native project CLI adapters are used','foregroundAuthorized':True,'backgroundCompatibilityClaimed':False,'nativePixels':'screencapture window-ID PNG copied unchanged; no resizing/cropping/annotation','elapsedSeconds':round(time.monotonic()-started,3),'steps':85,'guardedKeys':len(actions),'visualReview':'pending'})
  write(job/'finish.json',{'status':'captured','frames':12,'files':files});print(json.dumps({'result':'capture-pass-review-pending','frames':12,'steps':85,'seconds':round(time.monotonic()-started,3)}),flush=True)
 except BaseException as error:
  write(job/'failure.json',{'locale':locale,'step':len(progress),'error':str(error),'frames':len(files)})
  write(job/'finish.json',{'status':'failed','error':str(error)});raise
if __name__=='__main__':main()
