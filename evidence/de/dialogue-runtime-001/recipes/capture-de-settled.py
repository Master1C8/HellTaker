import subprocess,json,sys
from pathlib import Path
p=Path('evidence/de/dialogue-runtime-001/run'); name=sys.argv[1]
raw=subprocess.check_output(['/usr/bin/swift','tools/probe_window_inventory.swift','93687'],text=True)
(p/(name+'-windows.json')).write_text(raw)
w=[x for x in json.loads(raw) if x.get('kCGWindowOwnerPID')==93687 and x.get('kCGWindowName')=='Helltaker' and x.get('kCGWindowLayer')==0]
assert len(w)==1
subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(w[0]['kCGWindowNumber']),str(p/(name+'.png'))],check=True,timeout=30)
