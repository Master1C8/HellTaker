from pathlib import Path
from datetime import datetime,timezone
import json
ROOT=Path(__file__).resolve().parents[2];RUN=Path(__file__).resolve().parent
FIELDS=['input_tokens','cached_input_tokens','output_tokens','total_tokens']
def timestamp(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
receipts=sorted(ROOT.glob('evidence/screenshot-cli-2026-10-24-*/ */job*.json'))
receipts=sorted(p for r in ROOT.glob('evidence/screenshot-cli-2026-10-24-*') for p in r.glob('*/job*.json'))
cache={};rows=[]
for p in receipts:
 d=json.loads(p.read_text());sid=d.get('sessionId')
 if not sid:continue
 if sid not in cache:
  counts=[]
  for path in Path('/Users/antonkrutov/.codex/sessions/2026/10/24').glob('*'+sid+'*.jsonl'):
   for line in path.open():
    event=json.loads(line);payload=event.get('payload',{})
    if event.get('type')=='event_msg' and payload.get('type')=='token_count':counts.append((timestamp(event['timestamp']),payload['info']['total_token_usage']))
  cache[sid]=sorted(counts,key=lambda x:x[0])
 start=timestamp(d.get('startedAt',d['createdAt']));end=timestamp(d['endedAt']) if d.get('endedAt') else datetime.now(timezone.utc)
 prior=[u for t,u in cache[sid] if t<start];within=[(t,u) for t,u in cache[sid] if start<=t<=end]
 usage=d.get('usage');source='CLI turn.completed' if usage else 'unavailable'
 subtotal=None
 if not usage and within:
  base=prior[-1] if prior else {k:0 for k in FIELDS}
  last=within[-1][1];delta={k:last.get(k,0)-base.get(k,0) for k in FIELDS}
  if all(v>=0 for v in delta.values()) and delta['input_tokens']+delta['output_tokens']>0:subtotal=delta;source='Nonoverlapping cumulative telemetry delta; incomplete failed-request/active tail remains unknown'
 if usage:usage={**{k:usage.get(k) for k in ['input_tokens','cached_input_tokens','output_tokens']},'total_tokens':usage['input_tokens']+usage['output_tokens']}
 rows.append({'locale':d.get('locale'),'sessionId':sid,'receipt':str(p.relative_to(ROOT)),'model':d.get('model',d.get('configuredModel')),'reasoning':d.get('reasoning',d.get('configuredReasoning')),'status':d.get('status'),'usage':usage,'measuredIncompleteSubtotal':subtotal,'source':source,'unmeasuredTail':not bool(usage)})
parent=Path('/Users/antonkrutov/.codex/sessions/2026/10/24/rollout-2026-10-24T19-43-55-01a16df0-6d8f-7472-9cb6-de389a9cc498.jsonl')
last=None;base=None;cut=None
for line in parent.open():
 d=json.loads(line);p=d.get('payload',{})
 if d.get('type')=='response_item' and p.get('role')=='user' and 'разберись в чем проблемы и доделай' in json.dumps(p.get('content'),ensure_ascii=False):base=last
 if d.get('type')=='event_msg' and p.get('type')=='token_count':last=p['info']['total_token_usage'];cut=d['timestamp']
coord={'scope':'Mixed orchestration, implementation, runtime diagnosis and reporting in the current repair request; exact orchestration-only split unavailable','cutoffUtc':cut,'usage':{k:last[k]-base[k] for k in FIELDS} if base else None,'unmeasuredReportingTail':True}
report={'attempts':rows,'coordinator':coord,'notes':['Cached input is a subset of input; reasoning is a subset of output. Neither is added twice.','CLI turn totals and cumulative deltas are alternatives for an attempt, never summed together.','Unknown failed-request usage is not zero. Counts are tokens, not monetary charges.','Previous-run attempts remain separate from current repair work; receipts identify each run and attempt. No descendant agents were authorized.']}
(RUN/'usage-accounting.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('COORDINATOR',coord)
print('CURRENT ATTEMPTS',[(r['receipt'],r['usage'] or r['measuredIncompleteSubtotal']) for r in rows if any('24-00'+n in r['receipt'] for n in ['2','3','4','5','6','7','8'])])
