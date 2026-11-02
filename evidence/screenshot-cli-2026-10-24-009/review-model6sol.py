from pathlib import Path
import json,os,subprocess
from datetime import datetime,timezone
RUN=Path(__file__).resolve().parent;job=RUN/'pt-BR';assignment=json.loads((job/'review-model6sol-assignment.json').read_text());state=assignment.copy();state.update(status='running',wrapperPid=os.getpid(),startedAt=datetime.now(timezone.utc).isoformat(),usage=None)
def save():(job/'review-model6sol-job.json').write_text(json.dumps(state,indent=2)+'\n')
env=os.environ.copy()
for key in ['CODEX_THREAD_ID','CODEX_PARENT_THREAD_ID']:env.pop(key,None)
with (job/'review-model6sol-stderr.log').open('x') as err,(job/'review-model6sol-events.jsonl').open('x') as out:
 p=subprocess.Popen(assignment['command'],cwd=RUN.parents[1],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True);state['cliPid']=p.pid;save();p.stdin.write((job/'review-model6sol-prompt.txt').read_text());p.stdin.close()
 for line in p.stdout:
  event=json.loads(line)
  if event.get('item',{}).get('type')=='reasoning':event['item']={'type':'reasoning','content':'[Reasoning omitted]'}
  out.write(json.dumps(event,ensure_ascii=False)+'\n');out.flush()
  if event.get('type')=='turn.completed':state['usage']=event.get('usage');save()
 code=p.wait()
state.update(status='finished' if code==0 else 'failed',exitCode=code,endedAt=datetime.now(timezone.utc).isoformat());save()
