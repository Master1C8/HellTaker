"""Append one bounded, nonoverlapping coordinator-usage milestone."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'evidence/screenshot-coordinator-ledger.json'
FIELDS=['input_tokens','cached_input_tokens','output_tokens','total_tokens']
base=json.loads((ROOT/'evidence/screenshot-cli-2026-10-25-001/coordinator-baseline.json').read_text())
if OUT.exists():
 ledger=json.loads(OUT.read_text())
else:
 paths=['screenshot-cli-2026-10-25-001','screenshot-cli-2026-10-25-004','screenshot-cli-2026-10-25-005','screenshot-cli-2026-10-25-006']
 rows=[json.loads((ROOT/'evidence'/p/'coordinator-usage.json').read_text()) for p in paths]
 ledger={'sessionId':base['sessionId'],'baseline':base['baseline'],'intervals':rows,'notes':['All intervals are nonoverlapping cumulative deltas.','Mixed coordination, diagnosis, implementation and verification where applicable; exact orchestration-only split unavailable.','Cached input is within input, reasoning within output; never added twice.','Each cutoff excludes subsequent reporting/model/platform overhead; counts are not charges.']}
journal=next(Path('/Users/antonkrutov/.codex/sessions/2026/10/24').glob('*'+base['sessionId']+'*'))
with journal.open('rb') as f:
 f.seek(max(0,journal.stat().st_size-262144));lines=f.read().splitlines()
last=cut=None
for line in lines:
 try:e=json.loads(line)
 except ValueError:continue
 if e.get('type')=='token_usage_record':last=e['payload']['thread_token_usage'];cut=e['timestamp']
assert last and cut
if cut!=ledger['intervals'][-1]['cutoffUtc']:
 used={k:ledger['baseline'][k]+sum(x['measurement'][k] for x in ledger['intervals']) for k in FIELDS}
 delta={k:last[k]-used[k] for k in FIELDS};assert all(v>=0 for v in delta.values())
 row={'sessionId':base['sessionId'],'scope':'Mixed capture coordination, monitoring, verification and accounting; exact orchestration-only split unavailable.','intervalStartCutoffUtc':ledger['intervals'][-1]['cutoffUtc'],'cutoffUtc':cut,'measurement':delta,'unmeasuredReportingTail':True}
 ledger['intervals'].append(row);OUT.write_text(json.dumps(ledger,indent=2)+'\n')
row=ledger['intervals'][-1]
print(json.dumps({'localCutoff':datetime.fromisoformat(row['cutoffUtc'].replace('Z','+00:00')).astimezone(ZoneInfo('Asia/Ho_Chi_Minh')).strftime('%H:%M:%S'),'measurement':row['measurement'],'scope':row['scope']},ensure_ascii=False))
