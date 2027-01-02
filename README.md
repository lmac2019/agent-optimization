# Agent Optimization

Command-line tools and a benchmark method for reducing the amount of log, test and configuration output sent to an agent. Start with the tools below in any workflow that can run local commands or accept their output. Measure task correctness and total cost together.

## Results at a glance

| Test | Observation | Practical takeaway |
| --- | --- | --- |
| [Repeated log lines](docs/results-53-55.md) | Fresh prompt tokens fell from 13,472 to 504 on a highly repetitive fixture. Both configurations passed 6/6 checks. | Across all log tests, the reduction was 13.1%. Measure your own mix. |
| [Project discovery](docs/round-56.md) | Guidance alone took 89.49 seconds versus 107.56 seconds for the installed setup. All three configurations passed 6/6. | Most savings came from requests with ambiguous filenames. |
| [Discovery replication](docs/discovery-replication.md) | Installed instructions passed 32/36 versus 30/36 with guidance. Guidance took 4.7% longer even excluding the two timeout pairs. | Keep the installed instructions. The earlier time saving did not repeat. |
| [OpenCode terminal filtering replay](docs/comparisons/terminal-filtering-replay.md) | The candidate passed 8/8 synthetic pairs and reduced serialized request bytes by 94.9% in each of two long-output cases. | Offline byte counts establish evidence retention on the fixtures. Model token use and live stability were unmeasured. |
| [Local engine replication](docs/comparisons/engine-replication.md) | Median new 32K lookup took 3.27 s on Seppia and 15.65 s on llama.cpp. Both passed 40/48 exact outputs. | Including startup, the six sessions took 455.6 s on Seppia and 434.1 s on llama.cpp. |
| [Installed OpenCode engine workflows](docs/comparisons/installed-open-code-workflows.md) | Seppia passed 5/6 and llama.cpp 6/6 under the fixture grader. | Seppia’s median was 19.739 s lower across five functionally matched pairs. No pair met the full clean gate on both. |
| [Local router reliability](docs/comparisons/router-reliability.md) | An intentional resource guard stop was confirmed. A separate unexpected-exit recovery passed offline tests. | Resource stops still require manual recovery. Live restart remains unverified. |
| [Local GPU headroom](docs/comparisons/gpu-headroom.md) | One short loaded v6 Low request left about 2.1 GiB free on a 24 GiB GPU. | Monitor loaded headroom separately from the launch floor. Concurrent workloads were untested. |
| [Process RAM monitoring](docs/comparisons/process-ram-monitoring.md) | Independent offline checks distinguish private commit from resident private RAM. | Use bounded evidence near a guard rather than attributing pressure from one snapshot. |
| [RTK and Headroom](docs/comparisons/README.md) | RTK omitted required lines on large diffs. Headroom reduced nested JSON input tokens by 49.8% in a direct replay with poor answer reliability. | Check critical evidence and correct answers alongside size and speed. |
| [OpenCode comparisons](docs/comparisons/README.md) | [Desktop models](docs/comparisons/desktop.md), DCP, Context Mode and Claude-Mem | Check complete exchanges and strict formatting. |

The tools run locally. The experiments used small, controlled workloads. A smaller reply does not establish lower cost per successful task.

## Quickstart

From the repository root, use Python 3.13. The commands create synthetic inputs under `work/quickstart`. They run offline and require no model, agent interface or third-party Python packages. If your shell provides Python as `python3`, use that executable in the examples.

~~~text
python -B -c "from pathlib import Path; p = Path('work/quickstart'); p.mkdir(parents=True, exist_ok=True); (p / 'build.log').write_text('INFO starting\nERROR disk full\nINFO done\n', encoding='utf-8'); (p / 'defaults.cfg').write_text('timeout=30\nworkers=2\n', encoding='utf-8'); (p / 'local.cfg').write_text('workers=4\n', encoding='utf-8')"
python -B tools/logscan.py work/quickstart/build.log --errors --context 1
python -B tools/cmdbrief.py --signals-only -- python -B -m unittest discover -s tools -p test_workflow.py
python -B tools/flatcfg.py work/quickstart/defaults.cfg work/quickstart/local.cfg --keys timeout workers
~~~

The scanner should find one error. The test wrapper should report `exit=0` for the bundled suite. The config merge should return `timeout=30` from the defaults and `workers=4` from the later override.

## What applies to your setup

| Component | Where it applies | Limits |
| --- | --- | --- |
| `logscan.py` | Local log files from any interface or model | The displayed groups and context are bounded. Use the source for exhaustive review. |
| `cmdbrief.py` | Trusted, noninteractive commands that can run as a subprocess | Preserves the command exit status. Output is sampled and overlong lines can be omitted. |
| `flatcfg.py` | Nonsecret flat `key=value` files and explicit merge order | Files are passed directly. Use a format-specific parser for sections, interpolation or richer syntax. |
| `psbrief.ps1` | PowerShell object pipelines | Shows a count and sample. Use the original pipeline results for bulk operations. |
| `track.py` | Local structured records of recurring problems | Use sanitized records. Frequencies reflect what was recorded. |
| `flatcfg_mcp.py` and `recall.py` | MCP-capable clients and local catalog-based lookup, respectively | The adapter needs a trusted nonsecret folder. Recall needs a reviewed catalog and its source files. |
| OpenCode plugins, Windows launcher and Round 55 controller | Historical OpenCode Local setup | Hooks, observed reasoning effort, resource checks and live replay depend on the original integration. |

Use the [comparison guide](docs/reproduce-on-another-interface.md) to measure a change in another interface. The tools do not establish speed, token savings or quality gains by themselves.

## Historical OpenCode results

The archived experiments used OpenCode Local with Qwen4 and other documented configurations. They include failed interventions, trade-offs and small-sample results. Differences in model, interface, permissions, caching and token accounting limit transfer.

- [Round coverage](COVERAGE.md) lists known evidence and gaps for rounds 00–55. The [optimization history](docs/optimization-history.md) retains the experiment details.
- [Results for rounds 53–55](docs/results-53-55.md) summarize log compaction, reasoning and project discovery. The [Round 55 report](docs/round-55.md) and [replay guide](benchmark/round55/REPLAY.md) include original and corrected grading, plus controller limits.
- The [desktop guide](docs/desktop-guide.md) describes the historical Windows setup. The [OpenCode verification notes](docs/opencode-offline-verification.md) list the adapter-specific checks and prerequisites.

## Provenance

The [manifest](MANIFEST.csv) records the source class, size and SHA-256 of each payload file. Historical table projections retain measurements and omit free-text fields. The original launcher and plugin hashes were checked against the Round 55 record before export edits.

## License

Original code and documentation in this repository are available under the [MIT License](LICENSE). External tools, model weights and datasets are governed by their respective licenses. The comparison reports do not bundle third-party software.
