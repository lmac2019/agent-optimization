# Comparing terminal filters and context compression

These Windows tests compare specific versions on synthetic workloads. They do not rank products across models. Each comparison answers a different question.

| Question | Result | Evidence |
| --- | --- | --- |
| Does shorter command output retain the information needed for review? | RTK 1.4.0 preserved exit codes but omitted required changes on both large diffs. Its native npm test retained the failure with 5.7% fewer bytes. | [First screen](terminal.md) and [extended screen](git-and-npm.md) |
| Does a compact representation preserve data? | Headroom 0.46.0 reduced the two complete JSON representations by 58–72% versus minification. A separate decoder reconstructed the data. For known fields, direct selection was smaller. | [Offline transformations](headroom.md) |
| Can the model use those representations? | In direct Qwen4 replay, 16 of 18 responses failed strict parsing. This limits what the test says about content accuracy. | [Unconstrained replay](qwen-replay.md) |
| Does requiring JSON resolve the problem? | All six short-control answers were valid JSON. Minified input gave 3/3 exact answers and Headroom gave 2/3. The predefined stop rule prevented further comparisons. | [Constrained control](json-control.md) |

[OpenCode terminal filtering replay](terminal-filtering-replay.md) measured request bytes and evidence retention across eight paired synthetic cases.

## Local inference engines

[Process RAM monitoring](process-ram-monitoring.md) explains private commit, resident private RAM and bounded snapshots around router events.

[Local GPU headroom](gpu-headroom.md) records one unloaded-to-loaded model observation and how the passive monitor reports VRAM, RAM and commit pressure.

[Local router reliability](router-reliability.md) records a confirmed resource guard stop and offline checks for a bounded unexpected-exit recovery and passive monitoring.

[Installed OpenCode workflows](installed-open-code-workflows.md) exercised native tools and real failing checks on six v6 Low maintenance tasks per engine. Both engines demonstrated terminal filtering. Fixed order and warm state limit the paired time comparison.

[Six paired starts on Standard v2](engine-replication.md) measured new and repeated prompts through 32K. Both engines passed 40/48 exact responses. Seppia was faster on new long inputs. Total session time favored llama.cpp.

[Windows CUDA comparison](windows-engines.md) on two original Qwen4 builds. Seppia passed both and was faster on two long lookups. Early stalls made both short suites slower overall. [Request data](../../evidence/windows-engines.csv)

[Strata and llama.cpp](strata.md) tested with two split Qwen4 builds. Both hit different Strata compatibility limits.

## OpenCode tools and desktop tests

- [Initial screen](plugin-screen.md) with [measurements](../../evidence/plugin-screen.csv). Follow-ups below replace the initial blockers.
- [DCP](dcp.md) cut the final request by 66.9% and the four requests together by 1.5% in a scripted exchange. [Request sizes](../../evidence/dcp.csv)
- [Context Mode and Claude-Mem](memory-context.md) both showed stale results in specific tests. Explicit purge and reindex worked for Context Mode. Claude-Mem restart failed on this Windows setup. [Checks](../../evidence/memory-context.csv)
- [Desktop model comparison](desktop.md) used live local inference. The plugin checks used controlled inputs and cannot establish live model token savings.

## How to interpret the evidence

- [Offline measurements](../../evidence/tool-comparison.csv) include repeated samples. The missing-marker count covers predefined checks only. Some checks reuse a fixture. RTK passed through the generic Python command. Its native npm test appears in the extended screen.
- [Model measurements](../../evidence/qwen-comparison.csv) cover saved representations sent directly to the same local model. Time includes the replay worker and grading. It excludes model startup, live transformation and agent routing. The local arm used contextual logscan for the stack trace and minification for JSON.
- The 39,300-token operating budget excluded the wide JSON pair from generation. The smaller representation fit individually. That establishes a potential capacity advantage, with no paired accuracy result.
- The original tool captures, software distributions, machine-specific harnesses and raw model responses are outside this comparison dataset. See the [replication guide](../reproduce-on-another-interface.md) for designing an independent test.

We retained the existing defaults. Test workload-specific alternatives with realistic acceptance checks before enabling them.
