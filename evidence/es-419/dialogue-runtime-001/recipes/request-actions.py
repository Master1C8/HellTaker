import json,hashlib,time,sys
from pathlib import Path
p=Path('evidence/es-419/dialogue-runtime-001/run')
step,ref,action,state,crops=sys.argv[1:];f=p/ref;n=int(step)
request={'action':action,'reference':ref,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'crops':json.loads(crops),'observedState':state,'verticalTolerance':0}
out=p/f'command-{n:02}.json';assert not out.exists();out.write_text(json.dumps(request,indent=2)+'\n')
for _ in range(35):
 if (p/f'after-{n:02}.png').exists():break
 time.sleep(1)
print((p/f'after-{n:02}.png').exists())
