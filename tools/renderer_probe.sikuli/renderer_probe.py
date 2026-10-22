# Jython 2.7; guarded native capture adapted from Stardew's Oculix runner.
from sikuli import *
import os, sys, subprocess, time, json
pid=int(sys.argv[1]); destination=sys.argv[2]
match=None
for candidate in App.getApps():
    if candidate.getPID()==pid:
        match=candidate
        break
if match is None:
    raise RuntimeError('Task-owned process is absent from Oculix application inventory')
print('PROBE_APP: '+str(match))
windows=match.getWindows()
print('PROBE_WINDOWS: '+str(windows))
if not windows:
    raise RuntimeError('Task-owned app has no accessible window')
match.focus()
wait(1)
window=match.window()
if window is None or window.getW()<100 or window.getH()<100:
    raise RuntimeError('No usable task-owned client window')
rect='%d,%d,%d,%d'%(window.getX(),window.getY(),window.getW(),window.getH())
path=os.path.join(destination,'native-window.png')
if subprocess.call(['/usr/sbin/screencapture','-x','-R'+rect,path])!=0:
    raise RuntimeError('Native region capture failed')
meta={'pid':pid,'application':str(match),'logicalBounds':[window.getX(),window.getY(),window.getW(),window.getH()],'visualReview':'pending','inputActions':'focus only; no clicks or keys'}
with open(os.path.join(destination,'capture.json'),'w') as f:json.dump(meta,f,indent=2)
print('PROBE_CAPTURED: '+path)
