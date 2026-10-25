#!/usr/bin/env python3
"""Collect measured usage through a fixed artifact cutoff without reading prompt text.

Read-only inputs: Codex session metadata/token events and completed job receipts.
No model requests. Cumulative snapshots are not added to per-request usage.
"""
import argparse
from collections import defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3


def moment(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cutoff", required=True, help="Recorded build cutoff as an ISO timestamp; never inferred from checkout mtimes")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    archives = sorted(root.glob("dist/*ui-correction*/*.zip"))
    assert len(archives) == 2
    cutoff = moment(args.cutoff)
    assert cutoff.tzinfo is not None, "The artifact cutoff must include its timezone"
    db = sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    sessions = db.execute(
        "SELECT id, rollout_path, model, source FROM threads WHERE cwd=? ORDER BY created_at",
        (str(root),),
    ).fetchall()
    receipts = {}
    for path in sorted((root / "evidence").rglob("*job.json")):
        job = json.loads(path.read_text())
        sid = job.get("sessionId")
        if not sid or not job.get("usage") or not job.get("endedAt"):
            continue
        if moment(job["endedAt"]) > cutoff:
            continue
        if sid in receipts:
            old = receipts[sid][1]
            earlier, later = sorted((old, job), key=lambda row: moment(row["endedAt"]))
            for field in ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens"):
                if field in earlier["usage"] and field in later["usage"]:
                    assert earlier["usage"][field] <= later["usage"][field], f"Conflicting receipts: {sid}"
            if moment(job["endedAt"]) < moment(old["endedAt"]):
                continue
        receipts[sid] = (path, job)
    records, evidence, seen, issues = [], [], set(), []

    def add(sid, model, usage, date, reference, requests, receipt=None):
        key = (sid, model)
        assert key not in seen
        seen.add(key)
        task_type, task, locale = "other", "Helltaker localization and engineering (mixed)", None
        if receipt:
            path, job = receipt
            locale = job.get("locale")
            if "cli-editorial-review" in str(path):
                task_type, task = "editorial-audit", "Game-text editorial review"
            elif "screenshot" in str(path):
                task_type, task = "runtime-visual-qa", "Localization screenshot review"
        row = dict(usageDate=date, taskType=task_type,
                   task=f"{task}; session {sid}", model=model, provider="OpenAI Codex",
                   usageSource=reference, inputTokens=usage["input_tokens"],
                   outputTokens=usage["output_tokens"],
                   notes="Fixed measured contribution through the installer artifact cutoff; subsequent work and unmeasured platform overhead excluded. "
                         + ("Session mixes task categories; no estimated category split." if task_type == "other" else "One session counted once; cached input and reasoning are subsets."))
        if locale:
            row["locale"] = locale
        for source, target in [("cached_input_tokens", "cachedInputTokens"),
                               ("reasoning_output_tokens", "reasoningTokens")]:
            if source in usage:
                row[target] = usage[source]
        assert row["inputTokens"] >= row.get("cachedInputTokens", 0)
        assert row["outputTokens"] >= row.get("reasoningTokens", 0)
        records.append(row)
        evidence.append(dict(sessionId=sid, model=model, usage=usage, source=reference,
                             measuredRequests=requests, cutoff=date))

    for session in sessions:
        path = Path(session["rollout_path"])
        if not path.is_file():
            issues.append(f"Missing journal: {session['id']}")
            continue
        model, created, previous, by_model, dates, counts = None, None, None, {}, {}, defaultdict(int)
        with path.open() as source:
            for line in source:
                event = json.loads(line)
                payload = event.get("payload", {})
                kind = event.get("type")
                if kind == "session_meta":
                    assert payload["id"] == session["id"]
                    created = moment(payload["timestamp"])
                stamp = moment(event["timestamp"])
                if stamp > cutoff or (created and stamp < created):
                    continue
                if kind == "turn_context":
                    model = payload.get("model")
                if kind != "event_msg" or payload.get("type") != "token_count" or not payload.get("info"):
                    continue
                info = payload["info"]
                cumulative, last = info.get("total_token_usage"), info.get("last_token_usage")
                if not cumulative or not last:
                    continue
                if cumulative == previous:
                    continue
                if previous is not None:
                    for field in ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens"):
                        if field in cumulative and field in previous and field in last:
                            assert cumulative[field] - previous[field] == last[field], (session["id"], event["timestamp"], field)
                previous = cumulative
                assert model, f"Unverified model: {session['id']}"
                usage = by_model.setdefault(model, defaultdict(int))
                for field in ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens"):
                    if field in last:
                        usage[field] += last[field]
                counts[model] += 1
                dates[model] = event["timestamp"]
        for model, usage in by_model.items():
            add(session["id"], model, dict(usage), dates[model], str(path), counts[model], receipts.get(session["id"]))
    journal_ids = {sid for sid, _ in seen}
    for sid, (path, job) in receipts.items():
        if sid in journal_ids:
            continue
        model = job.get("model") or job.get("configuredModel")
        if not model:
            issues.append(f"Unverified receipt model: {path.relative_to(root)}")
            continue
        assert job.get("freshSession") is True, f"Unverified receipt baseline: {path}"
        assert not job.get("inheritedHistory") and not job.get("inheritedCoordinatorHistory")
        add(sid, model, job["usage"], job["endedAt"], str(path), None, (path, job))
    assert not issues, issues
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = {"schemaVersion": 1, "records": records}
    report = dict(format="helltaker-fixed-artifact-model-usage-v1", cutoff=cutoff.isoformat(),
                  archives=[dict(path=str(p.relative_to(root)), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in archives],
                  records=evidence, uniqueSessions=len({r["sessionId"] for r in evidence}),
                  limits="Measured subtotal for identified project sessions and completed job receipts through the fixed build cutoff. Not a claim that all historical requests or platform overhead are available. Mixed coordinator work remains mixed; no estimated costs or token splits.")
    (args.output / "model-usage.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (args.output / "usage-evidence.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(dict(cutoff=cutoff.isoformat(), records=len(records), sessions=report["uniqueSessions"],
                          input=sum(r["inputTokens"] for r in records), output=sum(r["outputTokens"] for r in records))))


if __name__ == "__main__":
    main()
