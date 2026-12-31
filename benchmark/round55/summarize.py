"""Fold verified job evidence and optional active Codex turn usage into compact totals."""

import argparse
import datetime
import json
from collections import defaultdict
from pathlib import Path


def rollup(evidence):
    attempts = evidence["attempts"]
    final = {(row["case"], row["arm"]): row for row in attempts}
    groups = defaultdict(list)
    for row in final.values():
        groups[row["arm"]].append(row)
    summary = {}
    for arm, rows in groups.items():
        selected = {r["case"] for r in rows}
        scoped_attempts = [r for r in attempts if r["arm"] == arm and r["case"] in selected]
        complete_tokens = all(r.get("backend", {}).get("complete") for r in rows)
        summary[arm] = {
            "jobs": len(rows), "attempts": len(scoped_attempts),
            "clean": sum(r.get("clean", False) for r in rows),
            "accepted": sum(r.get("after", {}).get("accepted", False) for r in rows),
            "correct_reads_before_edit": sum(r.get("required_reads_met", False) for r in rows),
            "read_calls_ok": sum(len(r.get("reads", [])) for r in rows),
            "tool_errors": sum(r.get("tool_errors", 0) for r in rows),
            "denied": sum(r.get("denied", 0) for r in rows),
            "shell": sum(r.get("shell", 0) for r in rows),
            "markup": sum(r.get("markup", False) for r in rows),
            "seconds": round(sum(r.get("seconds", 0) for r in rows), 2),
            "profile_delta_bytes": sum(r.get("profile_delta_bytes", 0) for r in rows),
            "engine_requests": sum(r.get("backend", {}).get("engine_tasks", 0) for r in rows),
            "token_reconciliation_complete": complete_tokens,
            **{k: sum(r.get("backend", {}).get(k, 0) for r in rows) if complete_tokens else None
               for k in ("evaluated", "generated")},
            "conditions": {row["case"]: {"kind": row["kind"], "clean": row.get("clean"),
                                         "accepted": row.get("after", {}).get("accepted"),
                                         "seconds": row.get("seconds")}
                           for row in rows},
        }
    return summary


def usage(rollout, run_started, run_ended, snapshot):
    """Read only task-start markers and response accounting for the active turn."""
    entries = {}
    for line in rollout.open(encoding="utf-8"):
        if '"token_usage_record"' not in line[:160] and '"task_started"' not in line[:220]:
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        data = item["payload"]
        if data.get("type") == "task_started":
            entries.clear()
        elif item["type"] == "token_usage_record" and data.get("response_id"):
            when = datetime.datetime.fromisoformat(item["timestamp"]).timestamp()
            entries[data["response_id"]] = when, data["usage"]
    result = {"snapshot_time": datetime.datetime.fromtimestamp(
        snapshot, datetime.timezone.utc).isoformat()}
    for label, low, high in (
        ("active_turn_through_snapshot", 0, snapshot),
        ("live_run_window", run_started, run_ended),
    ):
        rows = [data for when, data in entries.values() if low <= when <= high]
        result[label] = dict(responses=len(rows), **{
            k: sum(row.get(k, 0) for row in rows)
            for k in ("input_tokens", "cached_input_tokens", "output_tokens")
        })
        group = result[label]
        group["uncached_input_tokens"] = group["input_tokens"] - group["cached_input_tokens"]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--rollout", type=Path)
    args = parser.parse_args()
    result = args.run / "results.json"
    regraded = args.run / "regraded.json"
    source = regraded if regraded.is_file() else result
    report = {"arms": rollup(json.loads(source.read_bytes()))}
    if args.rollout:
        report["hosted"] = usage(args.rollout, args.run.stat().st_birthtime, result.stat().st_mtime,
                                 datetime.datetime.now(datetime.timezone.utc).timestamp())
    print(json.dumps(report, indent=2))
