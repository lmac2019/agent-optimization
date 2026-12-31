"""Round 55 replay. Run with Python 3.13 on the OpenCode Local Windows host."""

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import types
import urllib.error
import urllib.request
from pathlib import Path

import cases
from controller import (
    OwnedProcess, atomic_json, available_port, capture, enforce, run_queue, snapshot, tree_bytes,
)


HERE = Path(__file__).resolve().parent
INSTALLED = Path.home() / ".config/opencode"
LAUNCHER = Path.home() / "AppData/Local/Programs/OpenCodeLocal/LocalQwen.py"
PORT = 18764
OPEN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
TIMING = re.compile(r"task\s+(\d+)\s*\|\s*(prompt )?eval time =\s+[0-9.]+ ms /\s+(\d+) token")
ORDER = [
    ("dispatch", "installed"), ("dispatch", "candidate"),
    ("billing", "candidate"), ("billing", "installed"),
    ("alerts", "installed"), ("alerts", "candidate"),
    ("transit", "candidate"), ("transit", "installed"),
]
OBSERVER = """import { appendFileSync } from 'node:fs'
export default {id:'round55.observer',async setup(ctx){
  await ctx.session.hook('http.request',async e=>{
    const url=new URL(e.request.url)
    if(url.hostname!=='127.0.0.1'||url.port!=='18764') throw Error('Non-local endpoint')
    const body=await e.request.clone().json()
    appendFileSync(TRACE, JSON.stringify({kind:e.kind,
      effort:body.chat_template_kwargs?.reasoning_effort ?? null,
      thinking:body.chat_template_kwargs?.enable_thinking ?? null})+'\\n')
  })
}}
"""


def server_mode(directory):
    """Keep the installed launcher and guards, redirecting its log and stop input."""
    source = LAUNCHER.read_text(encoding="utf-8")
    original = "(base/'last-start.log').open('wb')"
    if source.count(original) != 1:
        raise RuntimeError("installed launcher log expression changed")
    source = source.replace(original, "benchmark_log.open('wb')")
    namespace = {"__file__": str(LAUNCHER), "__name__": "round55_launcher",
                 "benchmark_log": directory / "engine.log"}
    exec(compile(source, str(LAUNCHER), "exec"), namespace)
    namespace["msvcrt"] = types.SimpleNamespace(
        kbhit=lambda: (directory / "stop").exists(), getwch=lambda: "q")
    sys.argv = [str(LAUNCHER), "benchmark"]
    namespace["start"]()


def load_launcher():
    spec = importlib.util.spec_from_file_location("LocalQwen", LAUNCHER)
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    return launcher


def fetch(url, authorization=None, timeout=2):
    headers = {"Authorization": authorization} if authorization else {}
    request = urllib.request.Request(url, headers=headers)
    with OPEN.open(request, timeout=timeout) as response:
        return json.load(response)


def wait_for(process, probe, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline and process.poll() is None:
        try:
            if probe():
                return True
        except (OSError, ValueError):
            pass
        time.sleep(0.25)
    return False


def clean_env(profile, key):
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("OPENCODE_", "ANTHROPIC_", "OPENAI_", "XDG_"))}
    for name in ("CONFIG", "DATA", "STATE", "CACHE"):
        env[f"XDG_{name}_HOME"] = str(profile / name.lower())
    for name in ("AUTOUPDATE", "MODELS_FETCH", "DEFAULT_PLUGINS", "CLAUDE_CODE",
                 "EXTERNAL_SKILLS", "LSP_DOWNLOAD", "SHARE", "VCS", "PROJECT_CONFIG"):
        env[f"OPENCODE_DISABLE_{name}"] = "1"
    env.update(OPENCODE_DONT_TXT="1", DO_NOT_TRACK="1", LOCAL_TEST_KEY=key)
    password = secrets.token_hex(32)
    env.update(OPENCODE_PASSWORD=password, OPENCODE_SERVER_PASSWORD=password)
    return env


def bootstrap(job, project, case, arm):
    profile = job / "profile"
    config = profile / "config/opencode"
    for name in ("config/opencode/plugins", "state", "cache", "data"):
        (profile / name).mkdir(parents=True)
    policy = json.loads((INSTALLED / "opencode.json").read_text(encoding="utf-8-sig"))
    provider = policy["providers"]["localqwen"]["settings"]
    if provider["baseURL"].rstrip("/") != f"http://127.0.0.1:{PORT}/v1":
        raise ValueError("installed model endpoint differs from guarded benchmark port")
    provider["apiKey"] = "{env:LOCAL_TEST_KEY}"
    policy.update(enabled_providers=["localqwen"], snapshots=False, share="disabled")
    permissions = [{"action": "*", "resource": "*", "effect": "deny"}]
    files = cases.fixtures(case)
    for action, paths in [
        ("read", files), ("edit", cases.sources(case)), ("apply_patch", cases.sources(case)),
        ("write", cases.sources(case)), ("glob", ["."]), ("list", ["."]),
    ]:
        for name in paths:
            absolute = project / name
            for path in dict.fromkeys((name, "./" + name, absolute.as_posix(), str(absolute))):
                permissions.append({"action": action, "resource": path, "effect": "allow"})
    policy["permissions"] = permissions
    atomic_json(config / "opencode.json", policy)
    guide = (INSTALLED / "AGENTS.md").read_bytes()
    if arm == "candidate":
        guide += cases.guidance(project).encode()
    (config / "AGENTS.md").write_bytes(guide)
    for plugin in sorted((INSTALLED / "plugins").glob("*.js")):
        shutil.copyfile(plugin, config / "plugins" / plugin.name)
    observer = OBSERVER.replace("TRACE", json.dumps(str(job / "requests.jsonl")))
    (config / "plugins/zzzz-round55.js").write_text(observer, encoding="utf-8")
    return profile, config


def event_stats(raw, project, sources):
    reads = []
    before_edit = set()
    seen_edit = False
    errors = denied = shell = edits = generated = input_tokens = 0
    text = markup = False
    tools = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        part = event.get("part", {})
        kind = event.get("type")
        if kind == "step_finish":
            tokens = part.get("tokens", {})
            generated += tokens.get("output", 0)
            input_tokens += tokens.get("input", 0) + tokens.get("cache", {}).get("read", 0)
        elif kind == "text":
            answer = part.get("text", "")
            text |= bool(answer.strip())
            markup |= bool(re.search(r"<(?:/?tool_call|function=|parameter=)", answer))
        elif kind == "error":
            errors += 1
        elif kind == "tool_use":
            state = part.get("state", {})
            tool, status = part["tool"], state.get("status")
            shell += tool in ("shell", "bash")
            errors += status == "error"
            denied += status == "error" and "permission denied" in str(state.get("error", "")).lower()
            evidence = {"tool": tool, "status": status}
            if tool == "read":
                args = state.get("input", {})
                file = Path(args.get("path") or args.get("filePath") or ".")
                try:
                    named = (project / file).resolve().relative_to(project.resolve()).as_posix()
                except ValueError:
                    named = "<outside project>"
                evidence["path"] = named
                if status == "completed":
                    reads.append(named)
                    if not seen_edit:
                        before_edit.add(named)
            if tool in ("edit", "write", "apply_patch", "multiedit") and status == "completed":
                edits += 1
                seen_edit = True
            tools.append(evidence)
    return dict(reads=reads, reads_before_edit=sorted(before_edit),
                required_reads_met=set(sources) <= before_edit, tool_errors=errors,
                denied=denied, shell=shell, edits=edits, markup=markup,
                final_text=text, cli_input=input_tokens, cli_generated=generated, tools=tools)


def parse_timings(raw):
    requests = {}
    for match in TIMING.finditer(raw):
        task, prompt, count = match.groups()
        values = requests.setdefault(task, {})
        key = "evaluated" if prompt else "generated"
        if key in values:
            raise ValueError("duplicate engine timing")
        values[key] = int(count)
    return requests


def grade(project, name):
    result = capture([sys.executable, "-B", "-I", HERE / "cases.py", project, name], 12)
    if result["exit"] in (0, 1) and result["stdout"].startswith(b"{"):
        return json.loads(result["stdout"])
    return {"accepted": False, "grader_status": result["status"]}


def evaluate(job, project, case, name, arm, launcher, key, engine, remaining):
    profile, config = bootstrap(job, project, case, arm)
    profile_start = tree_bytes(profile)
    env = clean_env(profile, key)
    port = available_port()
    url = f"http://127.0.0.1:{port}"
    authorization = "Basic " + base64.b64encode(
        f"opencode:{env['OPENCODE_SERVER_PASSWORD']}".encode()).decode()

    def ready():
        try:
            fetch(url + "/api/session")
        except urllib.error.HTTPError as error:
            if error.code == 401:
                fetch(url + "/api/session", authorization)
                return True
        return False

    prompt = cases.prompt(case)
    report = {"prompt_hash": cases.digest(prompt), "requested_effort": "auto",
              "guide_hash": hashlib.sha256((config / "AGENTS.md").read_bytes()).hexdigest(),
              "before": grade(project, name)}
    offset = engine.stat().st_size
    start = time.monotonic()
    with OwnedProcess(
        [launcher.cli, "serve", "--hostname", "127.0.0.1", "--port", str(port)],
        cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ) as service:
        if not wait_for(service, ready, min(18, remaining / 3)):
            return dict(report, status="startup", service_exit=service.poll())
        turn_start = time.monotonic()
        result = capture(
            [launcher.cli, "run", "--server", url, "--format", "json", "--agent", "build",
             "--title", "Round 55 maintenance"], min(115, max(1, remaining - 25)),
            payload=prompt.encode(), cwd=project, env=env,
        )
        report["seconds"] = round(time.monotonic() - turn_start, 2)
    report["startup_and_turn_seconds"] = round(time.monotonic() - start, 2)
    trace = job / "requests.jsonl"
    observed = [json.loads(line) for line in trace.read_text().splitlines()] if trace.exists() else []
    with engine.open("rb") as log:
        log.seek(offset)
        timings = parse_timings(log.read().decode(errors="replace"))
    report.update(event_stats(result["stdout"], project, cases.sources(case)))
    report["backend"] = {"requests": observed, "engine_tasks": len(timings),
                         "complete": len(observed) == len(timings) > 0 and
                         all(len(value) == 2 for value in timings.values()),
                         **{k: sum(value.get(k, 0) for value in timings.values())
                            for k in ("evaluated", "generated")}}
    report["backend"]["complete"] &= report["backend"]["generated"] == report["cli_generated"]
    report["profile_delta_bytes"] = tree_bytes(profile) - profile_start
    report["after"] = grade(project, name)
    report["clean"] = all([
        report["after"]["accepted"], report["required_reads_met"], report["final_text"],
        report["edits"] > 0, not any(report[k] for k in ("shell", "tool_errors", "markup")),
        result["status"] == "ok",
    ])
    report["status"] = result["status"]
    report["cli_exit"] = result["exit"]
    return report


def checked_hashes():
    targets = [LAUNCHER, INSTALLED / "opencode.json", INSTALLED / "AGENTS.md",
               *sorted((INSTALLED / "plugins").glob("*.js"))]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in targets}


def live(run):
    run.mkdir(parents=False, exist_ok=False)
    launcher = load_launcher()
    disks = (launcher.base, launcher.folder)
    sample = launcher.gpu_monitor()
    pre = snapshot(sample, disks)
    evidence = {"preflight": pre, "order": ORDER, "installed_hashes": checked_hashes(),
                "attempts": [], "owned_processes": {}, "state": "preflight"}
    atomic_json(run / "results.json", evidence)
    deadline = time.monotonic() + 25 * 60
    key = (launcher.base / "api.key").read_text().strip()
    try:
        enforce(pre, loading=True)
        available_port(PORT)
        for path in (launcher.cli, launcher.base / "engine/llama-server.exe"):
            if not path.is_file():
                raise FileNotFoundError(path.name)
        version = capture([launcher.cli, "--version"], 10)
        version_info = re.search(rb"\b\d+\.\d+\.\d+\b", version["stdout"] + version["stderr"])
        evidence["opencode_version"] = version_info.group().decode() if version_info else None
        with launcher.cli.open("rb") as binary:
            evidence["opencode_binary_sha256"] = hashlib.file_digest(binary, "sha256").hexdigest()
        evidence["opencode_version_exit"] = version["exit"]
        evidence["model"] = launcher.model
        with tempfile.TemporaryDirectory(prefix="local-", dir=run) as temporary:
            scratch = Path(temporary)
            engine = scratch / "engine.log"
            server = [sys.executable, "-B", "-u", __file__, "--server-mode", scratch]
            with OwnedProcess(server, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL) as model:
                evidence["owned_processes"]["launcher_pid"] = model.pid
                try:
                    auth = "Bearer " + key
                    ready = wait_for(model, lambda: (
                        any(x["id"] == launcher.model for x in
                            fetch(f"http://127.0.0.1:{PORT}/v1/models", auth)["data"])
                        and fetch(f"http://127.0.0.1:{PORT}/props", auth)
                        .get("modalities", {}).get("vision") is True
                    ), 253)
                    if not ready:
                        evidence["startup_exit"] = model.poll()
                        raise RuntimeError("local_model_startup")
                    evidence["loaded"] = snapshot(sample, disks)
                    evidence["state"] = "running"
                    atomic_json(run / "results.json", evidence)
                    print("Model ready. Running matched jobs.", flush=True)

                    def execute(item, attempt, remaining):
                        name, arm = item
                        if model.poll() is not None:
                            raise RuntimeError("owned model exited")
                        resources = snapshot(sample, disks)
                        enforce(resources, loading=False)
                        if checked_hashes() != evidence["installed_hashes"]:
                            raise RuntimeError("installed inputs changed")
                        case = cases.CASES[name]
                        identifier = f"{name}-{arm}-{attempt}"
                        job = scratch / identifier
                        project = job / "project"
                        cases.prepare(project, case)
                        row = evaluate(job, project, case, name, arm, launcher, key, engine, remaining)
                        saved = run / identifier
                        saved.mkdir()
                        for filename in cases.sources(case):
                            path = project / filename
                            if path.is_file() and not path.is_symlink():
                                shutil.copyfile(path, saved / Path(filename).name)
                        row.update(case=name, arm=arm, attempt=attempt, kind=case["kind"],
                                   resources=resources, workspace_bytes=tree_bytes(job))
                        return row

                    def record(row):
                        evidence["attempts"].append(row)
                        atomic_json(run / "results.json", evidence)
                        print(row["case"], row["arm"], row["attempt"], row["status"],
                              row.get("clean"), row.get("seconds"), flush=True)

                    evidence["state"] = run_queue(
                        ORDER, execute, record, limit=8, deadline=deadline,
                        retry_statuses={"startup", "timeout", "exit"},
                    )
                finally:
                    (scratch / "stop").touch()
                    try:
                        evidence["owned_processes"]["launcher_exit"] = model.wait(18)
                    except subprocess.TimeoutExpired:
                        evidence["owned_processes"]["forced_tree_cleanup"] = True
                    evidence["scratch_bytes_before_cleanup"] = tree_bytes(scratch)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        evidence["state"] = "blocked"
        evidence["failure_type"] = type(error).__name__
        evidence["failure_code"] = str(error) if isinstance(error, RuntimeError) else getattr(
            error, "winerror", None) or getattr(error, "errno", None)
    finally:
        try:
            available_port(PORT)
            evidence["port_free_after"] = True
        except OSError:
            evidence["port_free_after"] = False
        evidence["postflight"] = snapshot(sample, disks)
        evidence["installed_unchanged"] = checked_hashes() == evidence["installed_hashes"]
        evidence["retained_bytes_before_final_record"] = tree_bytes(run)
        atomic_json(run / "results.json", evidence)
        print(evidence["state"], len(evidence["attempts"]), evidence["port_free_after"], flush=True)
    return 0 if evidence["state"] == "complete" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", type=Path)
    mode.add_argument("--server-mode", type=Path)
    arguments = parser.parse_args()
    if arguments.server_mode:
        server_mode(arguments.server_mode.resolve())
    else:
        sys.exit(live(arguments.run.resolve()))
