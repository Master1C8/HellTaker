"""Aggregate nonoverlapping measured CLI requests and coordinator intervals."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
read=lambda p:json.loads(p.read_text())
keys=['input_tokens','cached_input_tokens','output_tokens','total_tokens']
rows=[];seen=set()
for run in sorted((ROOT/'evidence').glob('screenshot-cli-2026-10-25-*')):
 audit=read(run/'completed-audits.json')['locales'] if (run/'completed-audits.json').exists() else {}
 for p in sorted(run.glob('*/job.json')):
  job=read(p);locale=p.parent.name
  if job['status'] not in ('finished','failed'):continue
  identity=(job.get('sessionId'),job.get('startedAt'),job.get('endedAt'),str(p))
  assert identity not in seen;seen.add(identity)
  a=audit.get(locale,{})
  row={'run':run.name,'locale':locale,'status':job['status'],'result':job.get('result'),'sessionId':job.get('sessionId'),'model':job.get('model'),'reasoning':job.get('reasoning'),'startedAt':job.get('startedAt'),'endedAt':job.get('endedAt'),'usage':a.get('usage'),'usageComplete':a.get('usageComplete',False),'error':job.get('error')}
  if not job.get('cliPid'):row['modelExecution']='not launched; native stage failed before model execution'
  else:row['modelExecution']='executed; per-request journal measurements bounded to this assignment'
  rows.append(row)
measured=[r for r in rows if r['usage']]
coordinator=read(ROOT/'evidence/screenshot-coordinator-ledger.json')
summary={'scope':'Current unlocked-Mac continuation, including failed attempts. Previously accepted ru/es/es-419/pt-BR work excluded from model usage.','jobs':rows,'cliMeasuredSubtotal':{k:sum(r['usage'].get(k,0) for r in measured) for k in keys},'cliMeasuredAssignments':len(measured),'cliUnmeasuredExecutedAssignments':[r for r in rows if r['modelExecution'].startswith('executed') and not r['usageComplete']],'coordinatorMixedMeasuredSubtotal':{k:sum(i['measurement'].get(k,0) for i in coordinator['intervals']) for k in keys},'coordinatorCutoffUtc':coordinator['intervals'][-1]['cutoffUtc'],'coordinatorScope':'Mixed orchestration, implementation, native diagnosis, visual review and accounting; exact orchestration-only attribution unavailable.','descendantAgents':'No collaboration subagents spawned; independent language CLI chats are reported individually above.','notes':['Cached input is a subset of input; reasoning is within output. Neither is added twice.','CLI request measurements use nonoverlapping assignment time bounds, including same-chat review retries.','Coordinator intervals are cumulative nonoverlapping deltas. Current reporting tail and platform overhead remain unmeasured.','Counts are tokens, not monetary charges.']}
output=ROOT/'evidence/screenshot-continuation-usage.json';output.write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k.endswith('Subtotal') or k in ['cliMeasuredAssignments','coordinatorCutoffUtc']}))
