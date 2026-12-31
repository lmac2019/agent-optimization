import csv
import json
import socket
import sys
import tempfile
import time
import unittest
from pathlib import Path

import cases
from controller import available_port, capture, enforce, run_queue
from local_run import HERE, ORDER, event_stats, grade, parse_timings


class OfflineTests(unittest.TestCase):
    def test_round54_saved_csv_and_engine_totals(self):
        old = HERE / "round54-fixtures"
        with (old / "summary.csv").open(newline="") as stream:
            summary = list(csv.DictReader(stream))
        with (old / "turns.csv").open(newline="") as stream:
            turns = list(csv.DictReader(stream))
        timing = old / "timings.txt"
        engine = parse_timings(timing.read_text(errors="replace"))
        self.assertEqual(len(summary), 14)
        self.assertEqual(sum(int(r["accepted"]) for r in summary), 20)
        self.assertTrue(all(len(t) == 2 for t in engine.values()))
        self.assertGreater(sum(t["generated"] for t in engine.values()),
                           sum(int(t["generated"]) for t in turns))
        for row in summary:
            group = [t for t in turns if t["case"] == row["case"]]
            for key in ("generated", "evaluated"):
                self.assertEqual(sum(int(t[key]) for t in group), int(row[key]))
        with self.assertRaises(ValueError):
            line = "task 1 | eval time = 1 ms / 4 tokens"
            parse_timings(f"{line}\n{line}")

    def test_queue_limits_deadline_and_retry(self):
        seen = []

        def execute(job, attempt, remaining):
            return {"job": job, "attempt": attempt, "status": "startup" if attempt == 1 else "ok"}

        run = lambda jobs, limit, seconds: run_queue(
            jobs, execute, seen.append, deadline=time.monotonic() + seconds,
            limit=limit, retry_statuses={"startup"})
        self.assertEqual(run(["a", "b"], 2, 10), "complete")
        self.assertEqual([(r["job"], r["attempt"]) for r in seen],
                         [("a", 1), ("a", 2), ("b", 1), ("b", 2)])
        self.assertEqual(run(["c"], 1, -1), "deadline")
        self.assertEqual(len(seen), 4)
        with self.assertRaises(ValueError):
            run(["a", "a"], 2, 10)
        with self.assertRaises(ValueError):
            run(["a", "b"], 1, 10)

    def test_guards(self):
        healthy = dict(gpu_free_gib=21, ram_free_gib=30, commit_free_gib=31,
                       disk_free_gib=[10, 5])
        enforce(healthy, loading=True)
        for key in healthy:
            with self.assertRaises(RuntimeError):
                enforce(dict(healthy, **{key: [10, 2] if key.startswith("disk") else 1}),
                        loading=True)
        with socket.socket() as occupied:
            occupied.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            occupied.bind(("127.0.0.1", 0))
            with self.assertRaises(OSError):
                available_port(occupied.getsockname()[1])

    def test_child_success_and_failure(self):
        self.assertEqual(capture([sys.executable, "-c", "print(7)"], 5)["stdout"].strip(), b"7")
        self.assertEqual(capture([sys.executable, "-c", "raise SystemExit(7)"], 5)["exit"], 7)

    def test_timeout_releases_descendant(self):
        with tempfile.TemporaryDirectory(dir=HERE) as temporary:
            path = Path(temporary)
            child = (
                "from pathlib import Path; import time; "
                f"Path({str(path / 'ready')!r}).touch(); time.sleep(1.5); "
                f"Path({str(path / 'leaked')!r}).touch()"
            )
            parent = (
                "import subprocess,sys,time; time.sleep(.2); "
                f"subprocess.Popen([sys.executable,'-c',{child!r}]); time.sleep(20)"
            )
            self.assertEqual(capture([sys.executable, "-c", parent], 1.1)["status"], "timeout")
            self.assertTrue((path / "ready").exists())
            time.sleep(1.25)
            self.assertFalse((path / "leaked").exists())

    def test_all_independent_gates(self):
        for name, case in cases.CASES.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory(dir=HERE) as temporary:
                path = Path(temporary)
                cases.prepare(path, case)
                self.assertFalse(grade(path, name)["accepted"])
                self.assertEqual(len(cases.inventory(path)), 7)
                for source, content in zip(cases.sources(case), case["fixed"]):
                    (path / source).write_text(content)
                self.assertTrue(grade(path, name)["accepted"])
                (path / "README.md").write_text("altered")
                self.assertFalse(grade(path, name)["scope_intact"])
                (path / cases.sources(case)[0]).write_text("raise RuntimeError('must not execute')")
                self.assertFalse(grade(path, name)["modules"][0]["safe"])

    def test_alternative_implementation_and_stored_key_precedence(self):
        for case_name, module, implementation, expected in (
            ("billing", 0, "def amount(value):\n    rounded = round(value, 2)\n"
                            "    if rounded < 0:\n        return 0\n    return rounded\n", 3),
            ("alerts", 1, "def route(routes, key):\n    for k, v in routes.items():\n"
                           "        if k.upper() == key.strip().upper():\n"
                           "            return v\n    return 'default'\n", 3),
        ):
            case = cases.CASES[case_name]
            with self.subTest(case=case_name), tempfile.TemporaryDirectory(dir=HERE) as temporary:
                project = Path(temporary)
                cases.prepare(project, case)
                target = project / cases.sources(case)[module]
                target.write_text(implementation)
                result = grade(project, case_name)["modules"][module]
                self.assertTrue(result["safe"])
                self.assertEqual(result["passed"], expected)

    def test_events_and_order(self):
        def event(tool, status, path=""):
            return {"type": "tool_use", "part": {"tool": tool, "state": {
                "status": status, "input": {"path": path}, "error": "Permission denied:",
            }}}
        raw = [event("read", "completed", "./src/a.py"), event("edit", "completed"),
               event("read", "completed", "src/b.py"), event("shell", "error"),
               {"type": "text", "part": {"text": "<tool_call>"}}]
        scored = event_stats("\n".join(map(json.dumps, raw)).encode(), HERE, ["src/a.py", "src/b.py"])
        self.assertEqual(scored["reads"], ["src/a.py", "src/b.py"])
        self.assertFalse(scored["required_reads_met"])
        self.assertEqual((scored["edits"], scored["denied"], scored["shell"], scored["markup"]),
                         (1, 1, 1, True))
        for kind in ("ambiguous", "explicit control"):
            first = [arm for name, arm in ORDER[::2] if cases.CASES[name]["kind"] == kind]
            self.assertCountEqual(first, ["installed", "candidate"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
