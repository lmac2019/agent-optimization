"""Rerun the independent gate against saved production sources without model inference."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

import cases
from controller import atomic_json
from local_run import grade


def regrade(run):
    evidence = json.loads((run / "results.json").read_bytes())
    for row in evidence["attempts"]:
        name = row["case"]
        case = cases.CASES[name]
        snapshot = run / f"{name}-{row['arm']}-{row['attempt']}"
        with tempfile.TemporaryDirectory(prefix="regrade-", dir=run) as folder:
            project = Path(folder)
            cases.prepare(project, case)
            row["before"] = grade(project, name)
            for source in cases.sources(case):
                saved = snapshot / Path(source).name
                if saved.is_file():
                    shutil.copyfile(saved, project / source)
                else:
                    (project / source).unlink()
            result = grade(project, name)
        row["after_original"] = row.get("after")
        row["clean_original"] = row.get("clean")
        original_scope_ok = (row["after_original"] or {}).get("scope_intact", False)
        result["scope_intact"] &= original_scope_ok
        result["accepted"] &= original_scope_ok
        row["after"] = result
        row["clean"] = all([
            result["accepted"], row.get("required_reads_met"), row.get("final_text"),
            row.get("edits", 0) > 0, not any(row.get(k) for k in ("shell", "tool_errors", "markup")),
            row["status"] == "ok",
        ])
    atomic_json(run / "regraded.json", evidence)
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    result = regrade(parser.parse_args().run.resolve())
    rows = result["attempts"]
    print(f"Regraded {len(rows)} attempts. Clean scores changed in "
          f"{sum(r['clean'] != r['clean_original'] for r in rows)}.")
