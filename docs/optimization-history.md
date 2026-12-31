# OpenCode Local optimization tracker




## Decisions and progress

The goal is fewer tokens and less time per **correctly completed task**. Count retries, tool calls, hidden generation and summary calls. A terse answer that requires a follow-up can cost more.

| ID | Status | Work | Evidence or next check |
|---|---|---|---|
| 00 | Done | Record the old benchmark and migration | OpenCode 1.19.6 completed the sequence in 84.27 s. Installed Desktop and CLI are 2.6.7. |
| 01 | Verified offline | Reduce noisy log reads | Existing scanner found 24 of 24 matching records in one local log. See below. |
| 02 | Verified | OpenCode 2.6.7 | Isolated CLI comparison and real desktop startup complete. |
| 03 | Search tested, tool limits pending | Use bounded shell results and smaller tool limits | Compare scanner alone, then add caps. Include one failure buried in the middle of a log. |
| 04 | Enabled | Response style | Direct preference profile. Matched short-question sets used about 69% fewer generated tokens. |
| 05 | Enabled | Native compaction | 40% buffer, background off. Persistent API tests reduced peak context by about 25%. |
| 06 | Research complete | Compare external filters | RTK first for Git and test output. Context Mode only for repeated searches of long results. |
| 07 | Research updated | Third-party compaction | Additional storage and cache risks. No new package installed. |
| 08 | Proposed | Reduce memory retrieval | Search the local index first. Consider QMD only if ordinary search misses relevant notes. |
| 09 | Enabled | Automatic reasoning | Default routes by task and detected test failure. Explicit variants stay pinned. |
| 10 | Verified offline | Identify exact weights and review published experiments | Both shards match AtomicChat v6 AD-IQ4_XS. No Repair adapter in launcher. See model evidence below. |
| 11 | Measured | Local writes | Read-only storage check and desktop baseline available. |

## Local Qwen4 comparison

| Measure | Standard v2 | Uncensored v6 |
|---|---:|---:|
| Correct content | 20/20 | 19/20 |
| Correct with required format | 19/20 | 14/20 |
| Median routine time | 4.715 s | 3.525 s |
| Routine generated tokens | 4640 | 3658 |
| Total warm time | 218.84 s | 133.81 s |
| Total processed input tokens | 101336 | 101820 |
| Total generated tokens | 10966 | 4808 |
| Final recall time | 61.56 s | 2.39 s |
| Final recall generated tokens | 5157 | 115 |

[Per-turn data](../evidence/tables/Qwen4-comparison.csv) includes the initial health check. Totals above exclude it and model loading. The 26 timed turns include six checkpoint acknowledgements outside the 20 scored answers. Server token counts include summary work and cache effects. The compaction column is cumulative within a session.

**Scope.** OpenCode 2.6.7 standalone with isolated test files, llama.cpp b12969, 65,536 context, 8,192 output limit, Q8 KV, one slot, 13 CPU expert layers, low effort requested. Six routine tasks repeated three times, then one file decision and one recall check in a longer conversation. Identical prompt hashes across builds. Standard ran first. Different quantization builds and a single long session per build limit generalization.

**Weights.** [Standard AD-IQ4_XS v2](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/tree/d6be179a3b6b9611b4a9e220afe36ac774a41db3) was verified and stored alongside [uncensored AD-IQ4_XS v6](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/tree/v6) on local storage. No Repair adapter.

**Quality.** Both passed all nine edits and six acknowledgements. Standard wrapped one correct answer in Markdown. Uncensored wrapped five, including one with extra explanation, and separately reversed the ID tie-break once. The content score accepts a correct payload inside Markdown. Strict scoring requires the requested reply. Prefer standard for automation with strict output requirements. Uncensored remains the faster option in this sample.

**Compaction.** Each session had one database-confirmed compaction at checkpoint six and zero reported truncations. Main request input fell from 48,642 to 11,495 tokens on standard and 48,303 to 11,736 on v6. Both recalled the exact code, decision, command and six markers without tools. Standard spent 5,157 generated tokens on this single recall, accounting for much of the timing gap. Repeat with a late correction and two compactions before considering a third-party compactor. Minimum sampled free VRAM / RAM was 3.6 / 2.4 GiB on standard and 6.2 / 8.3 GiB on v6. Load times and memory depend on background activity and file caching.

**Memory.** Seven CPU expert layers left under 1 GiB free VRAM on standard. Both scored runs used 13. Excluded pilots, a v6 run stopped for low VRAM and a loader monitor timeout. The completed v6 run used direct NVIDIA NVML readings checked against nvidia-smi. No production settings changed.



## Model evidence

**Keep v6 without Boost as the baseline.** For this PC, first reduce unnecessary tool output and compare background compaction on versus off. Explore reasoning changes only when logs show excess generation or failed calls. No public controlled comparison located for this exact combination of v6 AD-IQ4_XS, Windows, RTX 4090, llama.cpp build 12969, low reasoning and OpenCode 2.6.7.

### Identity check

Read both files under `[local path]` and compared full SHA-256 values with AtomicChat’s published v6 pointers. Version 1.8 uses identical names. The first shard distinguishes them.

| Shard | Verified SHA-256 |
|---|---|
| [v6 part 1](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/blob/v6/Qwen4-35B-A3B-Uncensored-AD-IQ4_XS-00001-of-00002.gguf) | `75b95aff33b71cbe5d90eb971aa3e98864f77eb46bb27321ff096f10f5f51135` |
| [v6 part 2](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/blob/v6/Qwen4-35B-A3B-Uncensored-AD-IQ4_XS-00002-of-00002.gguf) | `e9fc67c0527a3c4f3e38f58da39378a276bd32f9b4583968964c75e45ac0b1f4` |

The launcher requests low effort, temperature 1.0, top-p 0.95 and top-k 20. Those three sampling values align with [Qwen’s thinking defaults](https://huggingface.co/Qwen/Qwen4-35B-A3B). Client overrides remain unverified. Use one consistent reasoning control. A prior test combined low effort with thinking disabled and the template rejected it.

### Ranked evidence for future decisions

1. **Keep command output small.** The previous local run spent 49,674 fresh input tokens on one post-summary request. This is a stronger lead for the observed delay than speculative reasoning changes. The synthetic input was user text, so command filters cannot fix that specific replay. Run a separate real Git or noisy test-output task for RTK. A [Qwen4 issue report](https://github.com/QwenLM/Qwen4/issues/26) found 12/24 empty replies with long prompts on one Seppia build and 0/8 with a shorter client prompt. Different clients, quantization and engines limit the comparison.
2. **Avoid assuming a 19% saving from Repair.** [AtomicChat’s original comparison](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF) changed v1.8 to v6 plus Repair. [The separate Boost panel](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-Unlooped-GGUF) identifies Boost as Repair. At xhigh on an H100 it raised LiveCodeBench from 34/48 to 37/48 with mean tokens rising from 3,683 to 3,774. AIME fell from 23/30 to 19/30. Five of six matched sets used more tokens. Consider only for coding accuracy.
3. **If generation loops appear**, a [community logit-bias experiment](https://www.reddit.com/r/LocalLLaMA/comments/1ytm6bo/cut_qwen4s_thinking_by_57_on_agent_turns_without/) on the named quant reported 5,663 → 3,901 → 2,447 thinking tokens per agent turn at zero, −2 and −4 bias. Ten selected turns from one session, patched Strata, repacked embedding table, RTX 3090, exact revision unknown. Tool choice was ungraded. The penalties affect final text too. Test a mild bias only in an isolated profile with tool correctness and exact-string checks.
4. **If willing to compare a different model**, the [Harness Hub OpenCode adapter](https://huggingface.co/harness-hub/Qwen4-35B-A3B-opencode-adapted) has the strongest task-specific evidence. At low effort, output per solved attempt fell 45% on Terminal-Bench 2.1 and 27% on the hard 51 SWE-bench Pro tasks. Score changes were −3.0 and −2.6 percentage points with intervals spanning zero. These were BF16 base-Qwen runs on OpenCode 2.2.7, vLLM, 256k. The [GGUF release](https://huggingface.co/harness-hub/Qwen4-35B-A3B-opencode-adapted-GGUF) explicitly lacks equivalent llama.cpp measurements. Do not assume transfer to AtomicChat weights.

No matching controlled Qwen4 AD-IQ4_XS evidence was located for RTK, Context Mode, Dynamic Context Pruning, QMD, Caveman or Sequential Thinking MCP. Treat them as experiments. Distinguish visible reply length, generated reasoning, fresh input and cached input when scoring.

## What was measured

One synthetic file task, six large numeric checkpoints and one final recall request. Both agents used the same Qwen4 weights and 65,536-token server. OpenCode had a minimal read-only tool set. Hermes had broader tools and thinking enabled for summaries. Results describe these runs only.

| Metric | OpenCode 1.19.6 | Hermes |
|---|---:|---:|
| Requested answers correct | 8/8 | 8/8 |
| Total elapsed time across turns | 84.27 s | 266.73 s |
| First request input | 2,701 | 13,027 |
| Peak input in one request | 58,802 | 54,529 |
| Input processed after cache reuse, all calls | 118,461 | 123,960 |
| Generated tokens, all calls | 1,499 | 13,410 |
| Summary generation tokens | 649 | 12,872 |
| Final recall request input | 50,160 | 54,529 |

**Main finding.** OpenCode started with 79% fewer input tokens, yet processed only 4.4% less fresh input overall. At checkpoint six it generated a summary and an extra response. The next main request processed 49,674 uncached tokens. That one request accounted for 42% of all OpenCode prefill. Prefill means processing input before generation. Check for similar cache loss on 2.6.7 before adding another compactor.

Evidence from the original run is in [per-turn measurements](../evidence/tables/benchmark.csv) and [model requests](../evidence/tables/model-requests.csv). The sixth OpenCode turn had four text events. The first answer was correct, but the entire event stream was longer than requested.

## First reduce what enters the model

**Local result.** On the saved 358-line `work/server5.log`, a full read would return 43,475 bytes. A literal search with three examples returned 409 bytes and reported 24 matches. A separate full-file count also found 24. The 99.1% reduction describes returned bytes for this particular query. Only three examples were displayed. It does not measure model tokens or prove that all diagnostics are preserved.

The prior Workflow measurements found an 88.2% reduction on 14 noisy files using a different tokenizer. Keep short output intact.

### PowerShell patterns

Run these from a project folder. Replace sample paths and test commands as appropriate. Save output locally before reading an excerpt. The scanner’s exit code describes the scan. Preserve the original process exit code separately.

```powershell
$scan = "./tools/logscan.py"
New-Item -ItemType Directory -Force work | Out-Null
python -m pytest -q *> work/tests.log
$testExit = $LASTEXITCODE
"Test exit code $testExit"
python $scan work/tests.log --errors --top 4 --width 160
python $scan work/tests.log --find 'FAILED' --top 3 --width 160
# If a hit needs investigation, replace 77 with its reported line number.
python $scan work/tests.log --at 77 --context 2 --width 180
```

| Need | Smallest useful first read |
|---|---|
| Changed files | `git diff --stat` and `git status --short`. Then request the relevant file’s diff. |
| Search | `Select-String -Path .\src\*.py -SimpleMatch 'target' \| Select-Object -First 5 Path,LineNumber` |
| Selected JSON fields | `Get-Content .\result.json -Raw \| ConvertFrom-Json \| Select-Object status,count` |
| Long logs | Save full text once, then use grouped errors, exact matches and line references. |
| Huge single-line data | Select fields or cap characters. A line count alone cannot contain minified JSON or base64. |
| Repeated checks | Report changed counts, a new failure or completion. Do not resend unchanged output. |

**Candidate limit.** The [OpenCode schema](https://opencode.ai/config.json) and [2.6.7 tool-output source](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/tool-output.ts) give defaults of 2,000 lines and 51,200 bytes. Test 300 lines and 12,288 bytes for tools that honor these limits. The byte ceiling falls 76%. Actual savings depend on the output. Keep an exact retrieval path for truncated content.

```json
{
  "tool_output": { "max_lines": 300, "max_bytes": 12288 }
}
```

This is a **merge fragment** for `~/.config/opencode/opencode.json`. Preserve providers, model and sharing settings. Check that the installed version honors each cap. Restore the prior configuration if it hides failures or creates extra reads.

## Short replies and skills

The existing `~/.config/opencode/AGENTS.md` already requests concise English. Test replacing that sentence with the following rule. Avoid stacking several style prompts.

> Lead with the result. For routine work, use up to three short bullets or 60 words. Include verification and any blocker. Skip the recap, repeated commands and optional next steps. Expand when asked or when accuracy, safety or the requested deliverable requires it.

**Optional skill idea.** Put the longer shell procedure in a project skill called `log-triage`. Trigger it for noisy tests, builds and logs. Return the original exit code, count, up to three examples, source lines and the full log path. Request more only when needed. [OpenCode skills](https://opencode.ai/docs/skills/) support hiding rarely used skills from automatic discovery. Keep the seven migrated skills available on demand and measure the first prompt before adding more.

## Compaction and memory

[OpenCode’s current guide](https://opencode.ai/docs/compaction/) describes automatic and background compaction as enabled by default, with about 15,000 recent tokens retained and a 15% buffer subject to a 16k minimum. Confirm the installed build’s effective behavior. The old 58,802-token trigger belongs to 1.19.6.

1. **Background.** Compare default behavior with `"compaction": {"background": false}`. One inference slot means summaries can compete with the main task. An unused early summary still costs tokens. Turning it off may increase pauses when compaction is due.
2. **Recent history.** Separately try `"compaction": {"keep": {"tokens": 8192}}`. Require exact recall of the initial instruction, latest correction, pending work and command. Revert if important details drop.
3. **Buffer.** Only if overflow remains a problem, try `"compaction": {"buffer": 18432}`. With a 65,536-token effective input window this targets 47,104 tokens. Earlier summaries may cost more. Avoid changing all three settings together.
4. **Memory.** Keep active instructions short. Search `~/.local/share/opencode/Local history/index.md` first. Open one matching transcript around the relevant lines. For long projects keep a small handoff with goal, constraints, verified state, changed paths and next check. Leave tool traces in files. Keep private archives out of cloud indexes.

## Third-party shortlist

These are project claims and integration leads. None has a measured saving on this machine.

| Candidate | Where it helps | Decision and trade-off |
|---|---|---|
| [RTK](https://github.com/rtk-ai/rtk) | Filters Git, build and test output before the agent reads it. Native Windows distribution. | **First external trial.** Compare `git status --short` with `rtk git status` and compare a failing test with raw logs. Start with explicit commands. A [past V2 integration issue](https://github.com/rtk-ai/rtk/issues/3463) makes hook verification worthwhile. Confirm exit codes and PowerShell behavior. |
| [Context Mode](https://github.com/mksglu/context-mode) | Stores long results locally and retrieves matching snippets through a search index. | **Second choice for repeated queries.** Project documents OpenCode 2 and Windows via Git Bash. Node 25.2.1 and Git Bash were found locally. Check shell semantics, tool overhead, local retention and search misses. |
| [Dynamic Context Pruning](https://github.com/Tarquinen/opencode-dynamic-context-pruning) | Removes duplicate tool results and lets the model compress stale spans. | **Compactor to trial first.** The maintainer warns that changed prefixes invalidate prompt caches. Compare total prefill and time after pruning. Avoid overlapping aggressive compactors. |
| [QMD](https://github.com/tobi/qmd) | Local Markdown retrieval using keyword search or semantic models. | **Defer.** Start with a small approved notes collection and keyword search only. Check Windows support before installation. Avoid extra model downloads or indexing the entire chat archive by default. |
| [Caveman](https://github.com/JuliusBrussee/caveman/blob/main/docs/HONEST-NUMBERS.md) | Shorter visible answers through a style skill. | **Low priority.** Its maintainer reports only 3% median improvement for standard mode over a concise control in a small non-Qwen test. Prefer plain English and measure total output. |
| [Sequential Thinking MCP](https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking) | Structured revision and branching for difficult reasoning. | **Hard tasks only.** Extra tool calls may increase context. Compare with native high reasoning on failed tasks. Keep only if fewer retries compensate for overhead. |

Before enabling a plugin, review its release, permissions, network destinations and data storage. Pin the trial version. Use synthetic data and one project first. Check that the plugin actually runs. Compare against the same task without it.

## Experiment protocol

Keep Qwen4-35B-A3B-Uncensored-AD-IQ4_XS, one slot, 65,536 context, Q8 cache and low requested effort fixed unless that is the variable under test. The launcher already uses Flash Attention, seven CPU expert layers, a 512 microbatch and lazy loading. Keep the memory guard active. Separately benchmark GPU placement, cache settings or speculative decoding only after the agent changes settle.

**Workloads.** Use one routine answer, one small edit with automated checks, a noisy failing test with a middle-of-log error, and a long session with a late correction. Repeat the long session across two compactions before adopting a compactor. The old harness references removed Hermes paths. Reuse the synthetic workload, not the old server scripts.

**Screen first.** Run one baseline and one candidate. Repeat promising changes three times in fresh sessions, alternate order and report median warm time. Record cold load separately. Compare elapsed time, uncached input, generated tokens, peak context, cache reuse, tool calls, retries, exact recall and missing diagnostics. Count background summaries through completion.

**Proposed adoption rule.** Keep correctness and required evidence intact. Aim for at least 20% less fresh input or 15% less elapsed time with no material regression elsewhere. For reply style, measure word count and follow-up rate separately. Disable the candidate and restore the saved setting if it loses a failure, forgets a constraint or adds retries.

| Date | ID | Version and change | Result | Decision / next test |
|---|---|---|---|---|
| [date omitted] | 00 | 1.19.6 matched run | 84.27 s, 118,461 prefill, 1,499 generated | Historical comparison only |
| [date omitted] | 01 | Offline log scan | 24/24 matches, 409 of 43,475 bytes returned | Keep for noisy logs |
| [date omitted] | 02 | 2.6.7 paired test | Standard 19/20 strict, v6 14/20. Both recalled all fields. | Test filtered command output next |


## Local subagents

[OpenCode agents](https://opencode.ai/docs/agents/) use separate child sessions. A parent can launch a named agent on a different model and receives a report automatically. Tested on CLI 2.6.7 with Qwen4 uncensored v6 at 13 CPU expert layers, low requested effort, and the existing Huihui Qwen3.5 4B abliterated Q4_K_M on a second loopback server. Helper used 16,384 context, thinking off and grep-only permissions in the scored comparisons. Both servers together left about 3.1 GiB of VRAM free during testing. The normal seven-layer launcher was not tested with this pairing.

| Search | Median seconds | Median peak parent input | Exact answers |
|---|---:|---:|---:|
| Simple direct grep | 2.79 | 1,112 | 3/3 |
| Simple delegated grep | 4.14 | 1,853 | 3/3 |
| 44 matches, direct | 3.20 | 2,336 | 3/3 |
| 44 matches, delegated | 5.64 | 2,026 | 3/3 |
| Same noisy files, targeted direct regex | 2.59 | 1,144 | 3/3 |

[Scored runs](../evidence/tables/Subagent-results.csv). Fresh sessions, 450-line synthetic logs with a target near the start, middle or end, explicit tool and reply templates. Parent input includes cached tokens and excludes child context. The direct baseline had delegation disabled, reducing tool overhead. Elapsed time includes child work. Results measure specific prompts, not autonomous routing or total token savings.

Earlier trials revealed important failures. Full-file delegation returned a fabricated test name after three subagent calls. A less precise prompt confused the log line with the source location. In one noisy case Qwen4 re-ran grep after delegation and reached 3,780 input tokens. A regex ending in a dollar anchor missed Windows line endings. Removing that anchor worked on these numeric fields.

**Decision.** Added concise search guidance to ~/.config/opencode/AGENTS.md with AGENTS.before-scout.bak as backup. No change to the launcher, model selection or provider configuration. Keep 4B experimental. The new instruction is guidance and has not been scored in autonomous use.


## Multi-file delegation

**Decision.** Keep direct, targeted search as the default. The 4B helper reduced median parent context on the service audits but returned the wrong service set on all three. For structured data, use a deterministic filter or merge and pass only the result to Qwen4.

| Measure | Direct Qwen4 | Qwen4 with 4B scout |
|---|---:|---:|
| Correct content | 8/9 | 4/9 |
| Exact reply | 6/9 | 2/9 |
| Median peak parent input | 2,094 | 2,724 |
| Median elapsed time | 6.78 s | 13.01 s |
| Median generated tokens across both servers | 336 | 1,151 |

| Workload | Direct correct | Delegated correct | Median parent input, direct / delegated |
|---|---:|---:|---:|
| Trace route → handler → backend across 9 files | 3/3 | 2/3 | 2,094 / 3,734 |
| Intersect two conditions across 24 service files | 3/3 | 0/3 | 2,784 / 2,341 |
| Resolve four layers of settings including zero | 2/3 | 2/3 | 1,697 / 2,847 |

[All 18 runs](../evidence/tables/Multi-file-results.csv). Three generated variants per workload, alternating order, fresh standalone sessions. Independent scripts checked the files against each answer key. Content credit requires the answer on its own line, allowing Markdown or surrounding commentary. Exact credit requires the requested text alone. Qwen4 also searched files itself on three delegated tasks and called the subagent twice on two others. Both successful delegated traces included parent searches.

Same v6 and 4B setup as above. Scout could use grep and read with a seven-step limit. Direct runs omitted the subagent tool. Reported parent input includes cached tokens, excludes child context, and measures the largest single parent request per run. Server logs confirmed helper inference on all nine delegated runs and no truncation. Elapsed times include first-use overhead with both servers resident. These are synthetic tool-directed tasks. Results apply to this pairing and workflow. The live configuration was unchanged.

## Single-model filtering

[Paired data](../evidence/tables/Filtered-Qwen4.csv) covers six synthetic cases in 12 fresh OpenCode CLI sessions. Three 24-file audits and three four-layer merges used the previous answer keys. One warm-up excluded. Order alternated. Only Qwen4 v6 ran, with 13 CPU expert layers and low effort requested.

| Measure | Direct search | Prefiltered |
|---|---:|---:|
| Correct requested values after review | 6/6 | 6/6 |
| Exact output | 2/6 | 6/6 |
| Median peak input including cached tokens | 3,587 | 1,232.5 |
| Median elapsed seconds | 7.145 | 1.625 |
| Total generated tokens | 2,209 | 395 |

The harness ran [flatcfg.py](../tools/flatcfg.py) before sending compact JSON to Qwen4. Times include Python startup and filtering (median 61 ms). This measures a prepared workflow. Actual agent-initiated tool calls add overhead. Use the script alone when its result fully answers the question. No inference is needed for a mechanical check.

For nonsecret flat UTF-8 files in PowerShell, pass explicit paths before the options.

```powershell
$filter = "./tools/flatcfg.py"
$files = (Get-ChildItem -File -Filter 'svc*.ini').FullName
python $filter $files --where state=active api_version=1
python $filter defaults.cfg region.cfg prod.cfg override.cfg --keys quota delay ttl workers
```

Merge output includes file and line. Later files override earlier ones, including explicit zero and empty values. Missing keys return null. Match output reports total and truncation. Increase --limit up to 100 if needed. Use a format-specific parser for sections, interpolation, quoted values or complex syntax. Nine edge checks passed. Guidance updated in ~/.config/opencode/AGENTS.md and backed up to AGENTS.before-flatcfg.bak. No automatic routing or provider changes.

## Automatic filter selection

[18 measured sessions](../evidence/tables/OpenCode-routing.csv) on Qwen4 v6 only. All three conditions used the same six synthetic tasks and neutral prompts. Each run had read and grep access. Two conditions added the local flatcfg_query tool. No shell, edits or delegation. The guided condition also requested plain, exact answers. The earlier prepared-input benchmark used different prompts and supplied the result upfront.

| Measurement | Direct | Tool available | Tool + guidance |
|---|---:|---:|---:|
| Correct requested values | 6/6 | 6/6 | 6/6 |
| Exact final format | 1/6 | 4/6 | 6/6 |
| Used filter | — | 4/6 | 6/6 |
| Used filter first | — | 1/6 | 1/6 |
| Total tool calls | 52 | 14 | 15 |
| Median peak input | 4,919.5 | 1,625.5 | 1,663 |
| Median seconds | 10.555 | 3.75 | 4.81 |
| Total generated tokens | 4,125 | 1,166 | 1,361 |

Direct and available runs alternated. Guided runs used a fresh model load later with different background resource use. Warm-up and model loading excluded. CLI startup, tool discovery and calls included. Peak input includes cached tokens. All correct values were checked against the existing answer keys, allowing explanations or markup for content only. The small sample and bundled output instruction limit conclusions about formatting and timing.

**Decision.** Keep the [local MCP adapter](../tools/flatcfg_mcp.py) optional. No global registration or launcher change. Prefer flatcfg.py alone for purely mechanical checks. The adapter is for a trusted single folder of nonsecret flat configs. Verify files are appropriate before enabling it. It has no shell or write function. It cannot identify all secrets. It accepts simple filenames and audit wildcards. Merges need explicit file order. No directory traversal, recursive matches or linked files. Six recorded guided calls replayed identically on the packaged adapter and 30 invalid requests were rejected.

To print a project-specific settings fragment from the intended nonsecret config folder, run the following in PowerShell.

```powershell
python ./tools/flatcfg_mcp.py --config .
```

Merge only the printed flatcfg entry into the project's mcp.servers section per [OpenCode MCP setup](https://opencode.ai/docs/mcp-servers/). The printed path is absolute. Remove that entry to disable. In the project instructions, use “For flat config tasks use flatcfg_query first, with files and either where conditions or keys in requested order. Check truncation. Return only the requested answer, no markup or explanation.” Use read-only permissions appropriate to the project. The benchmark profile was isolated and does not change normal client permissions.

## Exact responses and tool-free mode

[30 attempts](../evidence/tables/Qwen4-format.csv). OpenCode CLI 2.6.7, Qwen4 v6, low requested effort, 13 CPU expert layers, no smaller model. Compared current instructions against one added rule asking for only the requested format. The read and grep baseline got all 12 final values correct and 7 exact replies. The added rule got 10 correct and exact replies, omitted svc19 on one audit and timed out after 100 seconds on a self-contained question. The database showed 84 tool calls, 60 errors. No global rule change. The timed-out row has incomplete token data. The final file pair ran after a restart.

Six self-contained questions with the rule and tools disabled produced 6 correct values, 3 exact replies and 534 generated tokens vs 1,236 for the original baseline. Median peak input was 760 vs 1,359.5. This small follow-up changed both instructions and tool access from baseline. Markdown still appeared. Use a validator for machine input.

Installed the optional primary agent quick-local. An isolated mock provider checked model selection and zero tools versus 12 on default. The six live tests used equivalent tool permissions and the format rule in the test instructions, not the packaged primary profile. No model training or automatic chat collection.

## Command output filtering

[12 local sessions](../evidence/tables/Command-filter.csv) compared six matched synthetic command cases on the current Qwen4 v6 build. Low effort requested, 13 CPU expert layers, fresh CLI sessions with read and grep available. Alternating order with a separate warm-up. Harness ran each command, supplied its output, and timed command plus inference. This does not measure spontaneous selection or the gain over a well-targeted grep.

| Measure | Full | Filtered |
|---|---:|---:|
| Correct diagnostic, location and exit | 4/6 | 6/6 |
| Median peak model input | 5,201.5 | 1,320.5 |
| Median elapsed seconds | 4.54 | 2.595 |
| Median command time in ms | 25.5 | 72 |
| Median evidence bytes | 12,627.5 | 293.5 |
| Generated tokens, total | 632 | 754 |

The full-output runs substituted passing suite names for E404 and ValueError. Both were correct with filtering. Filtered generation rose 19%, including two unnecessary tools on the clean case. No model truncation. The 75% context reduction applies to these noisy cases. A separate 525-test Python suite produced 539 lines with an intentional failure. The installed filter returned 15 lines with the test, file, line, assertion and exit 1. The passing suite returned 4 lines and exit 0. Eleven additional checks passed.

**Use.** [cmdbrief.py](../tools/cmdbrief.py) is an explicit local wrapper. OpenCode guidance now suggests it for noisy noninteractive tests. No global interception. Backup is ~/.config/opencode/AGENTS.before-cmdbrief.bak. Example in a Python project with a test suite:

```powershell
python ./tools/cmdbrief.py -- python -m unittest discover -v
```

It runs the specified program, combines stdout and stderr, and returns the process exit code. It reports counts and selected diagnostic lines plus a tail. Default 16 evidence lines. Use --lines 40 before -- for more. Repeated messages are grouped, long lines may be clipped and a middle diagnostic can be omitted. It does not retain a raw copy. Use logscan.py on existing logs. Avoid for interactive processes, sensitive output, machine-readable pipelines or tasks requiring complete evidence. Redaction is best effort.

## PowerShell and retry protection

[Guard tests](../evidence/tables/Retry-guard.csv) include nine controlled OpenCode CLI tests, then five live Qwen4 cases and two follow-ups. The controlled tests used a scripted model endpoint with real tools. All nine passed. Nine additional JavaScript checks covered session boundaries, agent scope, changing output and successful writes.

Installed ~/.config/opencode/plugins/retry-guard.js for localqwen build, plan and bounded-local. The [OpenCode context hook](https://opencode.ai/docs/build/plugins/server) checks recent results in the current user turn. At two identical failed rounds, four consecutive all-failed rounds, or three identical unchanged read-only lookups, it removes tools for the next reply and asks for a status report. It checks both tool errors and the shell exit-code result. Successful writes do not count as repeated reads. It neither interrupts an active command nor stops multiple calls already issued in a single step. This is a loop safeguard, not a security boundary. Mixed success, changing arguments and errors reported as successful output can escape detection. A fresh user prompt starts a new window.

The optional bounded-local primary agent sets [eight model steps](https://opencode.ai/docs/agents/), with the eighth reserved for a reply. The default workflow still allowed nine distinct reads. Neither profile imposes a token budget or a wall-clock deadline.

Live CLI tests used Qwen4 v6, low requested effort, with real commands allowed only on generated files. A missing-file read was corrected successfully, though the model made extra calls. The copy passed a separate hash check. Simple arithmetic used no tools. The first forced retry stopped after two attempts but returned markup. The updated guard returned an accurate status after two attempts. A request to list 13 files was blocked twice by test restrictions, first for an added pipeline and then for a trailing dot from prompt punctuation. This live scan remains unverified. No shell permissions were widened.

[psbrief.ps1](../tools/psbrief.ps1) passed Windows PowerShell 5.1 and PowerShell 7.7 tests. A 500-file listing of Name and Length used 285 vs 17,902 JSON characters. A targeted search counted ten matches. Twelve copies verified by hash in each shell. Sampling reduces displayed text only. The full upstream pipeline still runs. Use it for nonsecret data. The sample cannot prove absence or replace validation of all items.

OpenCode instructions backed up at ~/.config/opencode/AGENTS.before-guard.bak. To disable the guard move retry-guard.js outside the plugins directory and restart OpenCode. Remove the bounded-local profile separately if needed.

## Reasoning budgets

**Decision.** Keep low effort without a global cap. A 128-token thinking limit saved 3.6% of generated tokens per exact success, with one fewer exact success. The 64-token cap cut generation but cost five exact successes. Thinking off led to far more visible text. No launch or OpenCode settings changed.

| Setting | Exact / 36 | Generated tokens | Tokens per exact success | Median seconds | Visible characters |
|---|---:|---:|---:|---:|---:|
| Low, current default | 23 | 3,016 | 131.1 | 1.253 | 458 |
| Low, 128 thinking tokens | 22 | 2,782 | 126.5 | 1.171 | 671 |
| Low, 64 thinking tokens | 18 | 2,656 | 147.6 | 1.022 | 1,361 |
| Off | 6 | 3,627 | 604.5 | 1.286 | 7,482 |

[144 trials](../evidence/tables/Qwen4-reasoning.csv). CSV labels cap and cap64 denote 128 and 64. Direct local llama.cpp chat requests with Qwen4 35B A3B uncensored AD-IQ4_XS v6, 13 CPU expert layers, 65,536 context, Q8 KV, temperature 1, top-p 0.95, top-k 20 and 1,536 completion limit. No truncation. Eighteen synthetic prompts with two seeds each, including JSON formatting, PowerShell results, merged settings, audits, code tracing and arithmetic. No tools or OpenCode overhead. Answers must match the reference and requested format. JSON object order and whitespace are ignored. A format failure can contain correct values. Generated tokens include failed attempts. Times exclude loading and warm-up. Cache effects, staggered runs and background activity limit timing comparisons. Two seeds on the same prompts are not 36 independent tasks.

Verified against the installed server. The field reasoning_budget had no measurable effect in the probe. [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-common.cpp) accepts reasoning_budget_tokens. An eight-token probe shortened the reported reasoning field. For off, the [Qwen4 template](https://huggingface.co/Qwen/Qwen4-35B-A3B) required compatible settings. Sent reasoning_effort off and enable_thinking false together in chat_template_kwargs. All 36 off requests had zero reported reasoning characters. Low and capped runs had nonzero reasoning fields. Character counts are separate from total token usage. Minimum sampled free VRAM and RAM were 4.43 and 4.04 GiB. Test server unloaded.

## Low vs high on multi-step tasks

[20 matched results](../evidence/tables/Qwen4-low-high.csv) and prompts, seeds and answer keys.

| Measure | Low | High |
|---|---:|---:|
| Correct final number | 8/10 | 9/10 |
| Correct and exact plain integer | 7/10 | 7/10 |
| Total generated tokens | 2,115 | 2,738 |
| Generated tokens per correct number | 264.4 | 304.2 |
| Total response time | 28.98 s | 36.47 s |
| Median response time | 2.21 s | 2.79 s |
| Incomplete responses | 0 | 0 |

**Decision.** Keep low as the default. High corrected the latest-file-size calculation (31 MB) and grid path count (48). It returned 35 on the Python trace, where low correctly returned 113. High cost 29.5% more generated tokens and 25.8% more elapsed time. With one matched seed per task the net difference of one answer is preliminary. No automatic routing was enabled.

If a perfect external check flagged just the two incorrect low results, adding the two recorded high responses would give 10/10 correct numbers for 2,472 tokens and 33.91 seconds before checking overhead. This is retrospective arithmetic, not a measured routing policy. A format check alone would miss both incorrect values.

**Method.** Ten new tasks covering scheduling, inventory, capacity, interval overlap, LRU cache, Python tracing, ordering, file records, grid paths and backoff. Verified all answer keys separately. Direct loopback llama.cpp requests on Qwen4 uncensored v6 with 13 CPU expert layers, no tools, temperature 1, top-p 0.95, top-k 20, 2,048 completion limit. Same user prompt and seed in each pair, alternating order. The server rendered different templates for the two requested effort levels. Reasoning character counts totaled 4,633 and 5,754 respectively. All responses stopped normally. Numeric credit allowed a correct integer on the last line with simple markup or earlier commentary. Exact credit required the correct integer alone. Loading and warm-up excluded. Minimum sampled free VRAM and RAM were 4.53 and 1.60 GiB. Model unloaded after testing.

## Effort level support check

Rendered the embedded chat template from the installed uncensored v6 GGUF offline with a single synthetic prompt. It produced distinct inputs for off, low, high and xhigh. It explicitly rejected medium and minimal. An unspecified effort with thinking enabled matched high. The launcher requests low. These levels match [Qwen's model card](https://huggingface.co/Qwen/Qwen4-35B-A3B). All four levels have live inference results across separate experiments. Token caps are independent settings and do not implement medium.

## Xhigh and OpenCode effort selection

[All 30 matched results](../evidence/tables/Qwen4-efforts.csv). Xhigh ran separately with the same local v6 model, 10 prompt hashes, seeds, 2,048-token completion limit, sampling and answer keys as the low/high trial. The server rendered distinct inputs for all three. No incomplete answers. One sample per task and level, no tool calls. Timing depends on background load.

| Effort | Correct number | Exact output | Generated tokens | Total seconds |
|---|---:|---:|---:|---:|
| Low | 8/10 | 7/10 | 2,115 | 28.98 |
| High | 9/10 | 7/10 | 2,738 | 36.47 |
| Xhigh | 10/10 | 8/10 | 3,642 | 53.99 |

Xhigh added extra formatting or text on the build and ordering cases. It used 72% more generated tokens than low. Keep low as default. Consider xhigh for difficult work where accuracy is worth the delay. Off was tested in the previous budget experiment on different prompts.

[Qwen's model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) agrees with the embedded template. The initial [OpenCode model variants](https://opencode.ai/docs/models/#variants) included medium. On CLI 2.6.7 a local test receiver observed that medium was sent. Updated only the localqwen model entry to use explicit chat_template_kwargs with matching enable_thinking and reasoning_effort. Saved original model entry at ~/.config/opencode/localqwen-before-variants.bak. After saving, a standalone CLI test with the saved model definition confirmed off, low, high and xhigh, with low for an unspecified variant. Medium, minimal, max and none failed model resolution before sending a request. Verified all four settings against llama.cpp apply-template. The desktop selector was not inspected. Restart the client for a fresh catalog.

## Automatic effort and verification

**Enabled** in `~/.config/opencode/plugins/adaptive-effort.js` (4,043 bytes). Restart OpenCode and leave the model variant on Default or unset. For the configured local Qwen4 v6 on Build, Plan or bounded-local, an [OpenCode request hook](https://opencode.ai/docs/build/plugins/server/) inspects the prompt and recent tool results. It leaves routine requests at low, selects high for investigation, research and comparisons, and selects xhigh for debugging. An explicit scan-then-debug request starts at low and switches after a tool round. This is a keyword rule, so ambiguous prompts can be misclassified.

A recognized failing check with failure text and a nonzero exit raises the next inference to xhigh once per user prompt. It does not execute another command or generate an extra request. Manual off, low, high and xhigh choices win. Quick-local, compaction and retry-guard stops are excluded. The plugin writes no logs or prompt history. Disable it by moving that JS file outside the plugins folder and restarting. The existing retry guard is independent.

**Verification** — 24/24 unit checks and 11/11 scripted CLI cases passed, including manual overrides. Real Qwen4 requests showed low for a file scan, high for an investigation, xhigh for a debug prompt and low → xhigh → low around a deliberate unittest failure. The next prompt returned 21 at low. The model correctly identified that the test got 5 for zero. It answered A on the separate high-effort investigation where B preserved zero. Treat routing and accuracy as separate results. These tests captured outbound effort, not a causal improvement in reasoning.

## Earlier automatic compaction

**Recommendation for log-heavy standalone runs** — Try the following native settings together. The persistent follow-up below supersedes this initial trial. A 40% buffer leaves about 39,322 tokens for active context on this 65,536-token model before OpenCode aims to summarize. A single large turn can cross that point. This rule measures size. It cannot tell which messages are redundant.

```json
{
  "compaction": {
    "auto": true,
    "buffer": "40%",
    "background": false
  }
}
```

The [official OpenCode v2 documentation](https://opencode.ai/docs/compaction/) describes a default 15% buffer with a 16k minimum, automatic summaries, and roughly 15k recent tokens kept. Increasing the buffer advances the trigger. Background summaries can be prepared in memory before the threshold and lost on restart. Standalone CLI launches for each prompt can therefore behave differently from a long-running desktop session. With background off the user waits on the turn that needs a summary. Summaries may omit details.

**Local data** — CLI 2.6.7 with Qwen4 v6, one llama.cpp slot, 13 CPU expert layers, 65,536 context, Q8 KV, 8,192 output limit. Each replay sent a memo, eight deterministic large telemetry packets with labels, a correction at checkpoint 7 and a final recall question. Default variant routed these calls to low. Total elapsed seconds exclude model loading and warm-up. Peak is the largest reported main-step input including cached reads. Summary requests count observed attempts, including background work. Applied summaries come from the isolated session database.

| Setting | Replay seconds | First applied | Applied summaries | Summary requests | Peak main input | Slowest turn |
|---|---:|---|---:|---:|---:|---:|
| Default | 84.86 | CP7 | 2 | 6 | 56,372 | 29.82 s |
| 40% buffer | 71.91 | CP5 | 1 | 6 | 38,118 | 24.56 s |
| 40%, background off | 54.20 | CP5 | 1 | 1 | 38,095 | 16.84 s |
| 40%, background off, repeat | 52.70 | CP5 | 1 | 1 | 38,016 | 14.43 s |
| Default, repeat | 87.41 | CP7 | 2 | 6 | 56,332 | 28.17 s |
| Default buffer, background off | 76.52 | CP7 | 2 | 2 | 56,368 | 28.51 s |

The last three trials used the same running server in the order shown. The first early pilot stopped before any checkpoints and was excluded. All six completed replays passed 48/48 acknowledgments and 6/6 final recalls, including CEDAR-742, paused, `verify --tier 5 --dry-run` and all eight labels in order. No server truncation flags were observed. Across two runs each, earlier on-demand compaction averaged 53.45 s versus 86.14 s for defaults, 37.9% less time and 32.5% less peak main input. Summed primary input including cached reads fell 16.5%. These figures exclude summary tokens and do not measure physical disk writes. The earlier setting ended around 38k tokens versus 10k after the default's second summary. A longer replay could change the result. [Review all 70 graded CLI turns](../evidence/tables/Adaptive-compaction.csv).

### Third-party options reviewed online

- [OpenCode Autocompact](https://github.com/N0K0/opencode-autocompact) supports per-session numeric thresholds and inheritance by child sessions. The author reports testing on 2.0.24. Compatibility with 2.6.7 remains unverified.
- [Dynamic Context Pruning](https://github.com/Tarquinen/opencode-dynamic-context-pruning) deduplicates repeated calls around compression and removes stale error inputs. The author warns that pruning can invalidate prompt cache entries. Its default 100k soft ceiling exceeds this local window. The [arafays fork](https://github.com/arafays/opencode-dcp) nudges the model to select ranges. A nudge can be ignored.
- [OpenCode Context](https://github.com/Benedek45/opencode-ctx) is the closest match for actual bloat detection. It can remove repeats and mask large old tool results. It archives source content on disk and leaves summary creation to the model. Its author reports 38.2% strict recall versus 18.1% for simulated native compaction on eight personal sessions, with wide uncertainty. This is not a local Qwen4 result.

No external pruning plugin, proxy or extra model was installed. Next priority is a persistent desktop replay with repeated PowerShell output, a changed file, a useful error buried in noise and a correction before the **second** summary. Hold the threshold fixed while comparing background on and off. Check exact recall, time and retained storage before changing global behavior.

## Local storage and launcher

**There are local writes.** Inference did not show any change to names, sizes or modification times of the five GGUF files under [local path] (66.20 GiB for both model builds and the projector). This was an inference test, with no training job. The router itself saves no history. OpenCode persists chat and tool data, and agents can modify files if allowed. Compaction reduces future input and does not erase session history.

| Observed area | Measurement |
|---|---|
| Installed desktop runtime created during the launch check | About 669 MiB on C across three newly created AppData folders. Browser engine about 406 MiB after counting shared hard links once. Roaming CLI and app state about 263 MiB. These are first-launch observations. They do not imply this cost per chat. |
| Existing OpenCode database | 7.68 MiB with WAL/SHM before and after. Test prompts went into isolated profiles. The normal data folder grew about 8 KiB at launch. |
| Test workspace since first snapshot | About +28 MiB, including scratch files. An isolated 11-turn test profile ended at 3.90–3.99 MiB including setup. The combined routing and long-session profile ended at 8.01 MiB. |
| Local model server | Last sampled process write counters for completed servers were 34,345, 22,462, 18,689 and 61,948 bytes. The last server handled three replays. Counts include non-disk I/O and exclude child processes. |
| Resource use | During the six completed CLI runs the minimum sampled free VRAM was 4.69 GiB, free RAM 3.25 GiB and remaining commit 16.15 GiB. The test servers exited. About 76 GiB on C and 178 GiB on D remained free. |

**How to measure again** — Storage checker compares known folders by filename metadata, with hard links counted once within each root. It runs on demand. Baseline, before desktop and after are compact snapshots. The first two inventories did not include the three desktop runtime paths or the existing desktop installation. Directory creation times and a separate prelaunch folder check confirmed the three new paths. The 431 MiB installed app predates this check. File sizes cannot measure SSD wear, pagefile writes, transient caches or unrelated activity.

```powershell
python -B ./tools/ocstorage.py --compare ./prior-storage-snapshot.json
```

**Desktop launcher** — [Guide](desktop-guide.md). Desktop now starts after preflight while model loading continues. The terminal shows free disk, memory, elapsed time and READY. Press Q there to release the model. The launcher uses the tested 13 CPU expert layers instead of seven for VRAM headroom, with potentially slower inference. It polls NVIDIA memory directly with a startup fallback to nvidia-smi. The disk guard stops its own server if either drive falls below 3 GiB. Six simulated launcher checks passed. A real start opened the desktop window and reached authenticated local readiness in 44 seconds. The test stopped the server. The first-run background notice still needed Quit because another application covered the button. The previous terminal-only symptom could have been startup delay or a loading failure. Its exact cause was not recorded.

Rollback with the server stopped by restoring `~/AppData/Local/Programs/OpenCodeLocal/the earlier launcher backup` over `LocalQwen.py`. Older sections describe earlier settings.


## Persistent OpenCode sessions

**Method.** Tested the local Qwen4 v6 instance through separate authenticated OpenCode 2.6.7 loopback servers, each kept alive for a complete replay. The fixture used the bounded-local agent, a fixed command allowlist and a dedicated database. This exercises the persistent API used for long sessions. Desktop rendering and real project history were outside this benchmark. The outgoing hook recorded metadata without changing the normal inference settings. Effort requested was Default and observed primary effort was low. One warm-up was excluded per replay.

Every long test included a memo, 14 packets of about 6,800 tokens each, three PowerShell reads of a 171-line log with one error in the middle and final recall. The log changed on the second read and stayed unchanged for the third. A correction at checkpoint 7 changed the command. All eight controlled replays passed the 152 checks for acknowledgments, log values and recall, including the 14 ordered labels and latest corrected command. Once per rapid on-demand condition the model also attempted an extra command, blocked by permissions. The pilot with an ambiguous storage instruction produced extra tool calls and is excluded.

**Trade-off.** Rapid means consecutive requests. Paced means seven seconds of simulated reading after each packet. The table excludes those pauses and warm-up. Peak input includes cached tokens. Evaluated prompt tokens come from llama.cpp timing lines across all model calls including summaries. Each condition has one replay per pace. Timing varies with other PC activity.

| Buffer | Background | Rapid seconds | Paced seconds | Peak input rapid / paced | Evaluated prompt tokens rapid / paced |
|---|---|---:|---:|---:|---:|
| Default | On | 102.62 | 81.70 | 53,174 / 53,193 | 146,871 / 146,886 |
| Default | Off | 89.71 | 84.65 | 53,162 / 53,246 | 112,233 / 111,368 |
| 40% | On | 103.70 | 82.00 | 43,393 / 43,286 | 146,987 / 146,839 |
| 40% | Off | 89.24 | 81.81 | 40,098 / 39,541 | 118,218 / 117,386 |

**Interpretation.** A 40% buffer with background off reduced peak input around 25% and evaluated prompt tokens around 20% compared with defaults. Rapid runs were 13% faster. Paced total wait was essentially tied. Background summaries at 40% reduced the worst paced wait from 15.16 to 9.33 seconds but increased overall inference work. Earlier standalone CLI gains of 38% should not be assumed on Desktop. The setting is based on size. Duplicate or stale content alone cannot trigger it. No third-party compactor was installed.

**PowerShell comparison.** In a separate matched pair with the brief candidate profile, Select-String instead of reading all lines saved 5,431 evaluated input tokens. Total wait on three lookup turns fell from 11.49 to 8.18 seconds. Whole-session times were 83.59 and 82.38 seconds. Both runs passed all checks. Filtering shifted the timing of summary creation and peak context rose. Use focused searches when the target is known. Keep full output available when exact coverage matters.

[Compaction matrix](../evidence/tables/Compaction-matrix.csv) · [Server counters](../evidence/tables/Server-tokens.csv) · [All graded turns](../evidence/tables/Persistent-turns.csv)

## Preference tuning

**Enabled.** The final benchmark condition used a concise response profile.

**Response length.** Eight self-contained questions were repeated twice per profile, with the same agent and tools denied. The initial import averaged 1,791 whitespace-separated words, 3,753 generated tokens and 45.63 seconds per set. The final version averaged 564 words, 1,175 generated tokens and 15.81 seconds. It added about 52 peak prompt tokens relative to the initial import. One sentence or up to three short bullets under 60 words is a default for simple prompts, not a strict output limit. Longer answers still occur.

**Quality limits.** A separate set of 12 questions tested supplied counts, explicit percentage requests, release decisions, backups and profile recall. The initial import emitted fake tool syntax in four answers. The final wording reduced this to one per 12 questions on two runs of the tools-disabled bounded-local agent. No such command executed. A separate chat-memory rule reduced tool attempts in one six-prompt pilot but exact-format passes fell from 11/12 to 10/12. Keep chat reminders explicit. The profile comparison uses simple content markers, not a correctness guarantee. Some answers calculated unrequested rates, so verify arithmetic independently.

[Profile results](../evidence/tables/Profile-comparison.csv) · [Session summary](../evidence/tables/Persistent-summary.csv)

Quick Local showed no fake calls across two 12-question runs, but sometimes asked for source files despite sufficient counts. Keep it optional. The Build probe did not complete within the test window. One simple database backup question generated over 8,000 tokens and the client timed out at 120 seconds. No command was authorized. Exclude this partial run from comparisons. Review the sample answers before treating markers as accuracy scores.

**Final verification and rollback.** The combined profile and 40% on-demand replay passed 19/19 checks, took 84.34 seconds, peaked at 39,625 main input tokens and applied 2 summaries. The global configuration changed only the compaction field. To revert compaction, remove that field or restore opencode.json.before-early40.bak in ~/.config/opencode if nothing else changed. Restart OpenCode. The global setting also applies to any other providers you add.

**Storage and memory for this 40-minute batch.** The scratch workspace grew 176.83 MiB before maintenance and 25.91 MiB after. Checkpointed 32 completed scratch databases, verifying their integrity and message counts. Removed 11 identical scratch copies of the terminal helper. No production history or GGUF file was edited. GGUF names, sizes and timestamps matched. Production database size change was +0 bytes. Minimum sampled free GPU, physical RAM and commit were 6.00, 3.63 and 13.05 GiB. One sampling gap during loading lasted about 38 seconds. The samples cannot establish absolute minima or physical SSD writes. [Test storage](../evidence/tables/Test-storage.csv) records database maintenance. Latest baseline is available for comparison.

**Next check.** Look for unwanted tool attempts after summarization on a real project. Validate before trusting any claimed command execution. Keep tools disabled when they are unnecessary. No unattended monitor remains.


## Build timeout and simulated tool output

**Enabled** in ~/.config/opencode/plugins/00-availability.js for primary Build calls to the exact local Qwen4 model and endpoint. With no tools present it explicitly states that files and commands are inaccessible. With tools present it asks for direct answers to advice and supplied-data questions and real tool results for project checks. No additional model calls, persistent logging, permissions or output caps. The no-tool instruction added about 57 input tokens in the matched fixture. Restart OpenCode to load it. Move just this file outside plugins and restart to revert.

The earlier 120-second timeout included a fabricated terminal transcript. The database recorded zero tool calls. A fresh original-profile run answered that question in 2.93 seconds but simulated calls on two other questions. A read-enabled baseline attempted 11 reads on the advice prompt and timed out on the next prompt after 42 seconds. The issue is intermittent. These data do not establish a general speedup.

**Checks.** Twelve offline scope and request-integrity tests passed. Four no-tool runs with the same text-only instruction passed 32/32 content marker checks without simulated-call flags. Three of those used a standalone candidate and one used the combined plugin. In three read-enabled trials using the combined wording, all six requested reads succeeded, first west then north-727. All 27 answer marker checks passed. The report question still triggered one, three and two unnecessary read attempts respectively, all denied. The first trial preceded an idempotence check on the plugin. The early rule-read pilot used an overly narrow path pattern and is excluded. Effort was Default, observed low. These are small synthetic tests. Markers do not prove full semantic accuracy. Only confirmed tool results establish that an operation ran.

**Storage.** Twelve isolated profiles were checkpointed and integrity checked after shutdown. About 39.5 MiB was recovered and the workspace retained about 6.3 MiB more than before these trials. Production database size and GGUF metadata were unchanged. [Results](../evidence/tables/Build-verification.csv) include exploratory variants and only completed requests from the timed-out control. [Storage record](../evidence/tables/Build-test-storage.csv) covers the scratch databases.

**Next priority** — Investigate repeated denied reads on self-contained questions without suppressing legitimate multi-file work. Check both actual tool events and answer accuracy.


## Unnecessary reads

**Enabled and verified.** The local Qwen4 Build plugin now reminds the model to use supplied counts when a short English summary request names a report and provides multiple counts. It keeps real tools available for additional work. No changes to permissions, output limits or other agents. Restart OpenCode for the new behavior. To revert, restore 00-availability.js.before-reports.bak over 00-availability.js in ~/.config/opencode/plugins.

**Decision.** A broader reminder slowed the second set of questions from 8.31 to 12.11 seconds per six questions. Retained the report-specific rule only. The final plugin passed 35 offline checks, including unchanged request bodies for unrelated summaries and protection against mistaking report.md for an inline report. The installed file matches the final replay by hash.

**Live testing.** Twenty exploratory six-task suites and three final suites in isolated OpenCode sessions, with read access to two fixtures and no writes or shell access for the model. After warm-up, the initial six tasks averaged 26.08 s with the prior plugin (three runs) and 14.18 s with the final plugin (two runs). Extra read attempts dropped from 4 to 1 per suite. This is a small sample. Final validation passed all 18 answer and file-result checks, including values changed between prompts. Three extra reads remained across all 18 tasks, including a duplicate read and denied attempts. The reminder cannot guarantee zero unnecessary reads. The separate fresh suite did not trigger the final reminder.

**Storage.** All test servers stopped. Checkpointing 23 scratch databases recovered about 63.7 MiB and left about 12 MiB of additional test workspace data. Production database size and GGUF metadata were unchanged. [Exploratory runs](../evidence/tables/Read-routing.csv) and [final validation](../evidence/tables/Read-final.csv) include requested and observed effort, timings and tool counts.

**Remaining priority.** Verify behavior on real projects with ordinary permissions and measure repeated reads of unchanged files before considering further restrictions. No benchmark is still running.

## Matched comparison

Comparison dashboard · [Per-turn results](../evidence/tables/Comparison-turns.csv) · [Server counters](../evidence/tables/Comparison-tokens.csv)

**Baseline.** OpenCode 2.6.7 Build, same local Qwen4 v6 IQ4_XS weights, sampler, 65,536 context, 8,192 output limit, one slot, Q8 KV, 13 CPU expert layers and low provider default. The baseline removed custom global instructions and plugins and used default compaction. Current used the installed files. Both used an isolated persistent profile with a metadata-only observer, disabled shell and writes, and read access to two synthetic files. Local model performance, safety settings, migration from Hermes, and optional external command helpers are outside this comparison. No model training was used.

| Workload, two rounds per setup | Baseline | Current | Main finding |
|---|---:|---:|---|
| Core tasks | 12/16 in 147.96 s | 16/16 in 30.00 s | Four baseline timeouts on two report questions in each round |
| Core tasks both passed | 27.96 s | 18.54 s | 1,954 → 917 client output tokens |
| Fresh questions | 12/12 in 28.78 s | 12/12 in 18.11 s | 2,216 → 1,043 output tokens. One initial wrong choice corrected in the final answer |
| Long chats | 20/20 in 128.53 s | 20/20 in 122.03 s | All four final recalls retained ticket, pause, corrected command and eight labels |
| Total | 44/48 in 305.27 s | 48/48 in 170.14 s | 131 → 12 recorded tool attempts. Four 30-second baseline failures dominate the timing |
| Same 44 passing turns | 185.27 s | 158.68 s | 14% less time and 50% fewer client output tokens, from 4,847 to 2,412 |

**Cost of compaction.** Peak long-chat input fell from 55,919 to 38,633 tokens. The longest wait rose from 16.08 to 31.52 seconds. Server-evaluated prompt tokens rose from 205,634 to 242,937 across both long chats, while generated tokens including summary work fell from 3,252 to 1,617. The short tasks also incurred higher input overhead from the extra instructions. Cache reuse and task length matter. Earlier buffer experiments used different packet sizes and histories. Keep the 40% setting for headroom, revisit background summaries if interactive latency is more important.

**Scoring and limitations.** Two passes in opposite order. Every long chat counts as ten turns, not ten independent jobs. Core questions resemble earlier tests. Fresh questions were held out. Short turns were limited to 30 seconds, long turns to 75 seconds. The two baseline runs resumed remaining independent tasks in clean profiles after timing out. Recorded times include client calls, exclude startup and warm-ups. A preliminary 75-second report timeout and a failed harness warm-up were excluded. Server counts exclude incomplete canceled generation so the baseline short-run total is a lower bound. Checks use output markers, successful reads and final answers. The scheduling answer that corrected itself passed. Both setups reused the requested facts without rereading and read the changed file correctly. No additional file cache was added.

**Portable startup safeguard.** A cold pilot on this PC briefly left about 1 GiB free RAM and was stopped before inference. A driver call delayed the original monitor. LocalQwen.py now samples system RAM, commit and disk independently once per second during startup. Below 4 GiB free RAM it requests a one-time trim of its own server working set. It stops its server on sustained low memory or low disk. Eleven simulated launcher checks passed. A separate live load reached READY and exited via simulated Q after 38.4 s. No GUI or background monitor remained from this test. Restore LocalQwen.py.before-ram-guard.bak to undo the launch change.

**Storage.** Checkpointing 16 scratch profiles reclaimed 48.38 MiB and left about 8.55 MiB additional workspace data. Production database size and GGUF metadata stayed unchanged. These are retained files, not physical writes. [Storage results](../evidence/tables/Comparison-storage.csv).

**Next priority.** Test a shorter shared instruction prefix to reduce prompt processing. Keep changed-file checks, report completion and fresh questions as regression tests. Preserve the global profile preferences.

## Priorities 1–4 · Test plan
Compare against the enabled profile, automatic effort and 40% foreground compaction. Test shorter instructions, a 30% buffer and size-sensitive summary guidance separately. Replay core and fresh prompts in reverse order. Exercise copies of the real Workflow filters, including a missing diagnostic, a proposed code change, PowerShell counts and an allowlisted shell read. Verify proposed corrections independently. Measure prompt processing, latency, correctness and retained files. Keep production settings until results justify a change.

### Command filters
- Installed the verified cmdbrief.py revision. Detection now precedes 300-character display clipping. A diagnostic buried in a 515-character line previously scored zero signals and was absent from output. The new version retains the diagnostic. Lines over 65,536 bytes are still omitted. Full logs remain necessary for exhaustive review. The prior copy is in work/base44.
- Use `python ./tools/cmdbrief.py --signals-only -- PROGRAM ARGS` for noninteractive diagnostic triage. On six identical native commands (five failures), old and new defaults both returned 656 Qwen tokens. The optional mode returned 304, down 54%, including Windows line endings. Output sizes were 1,737 and 785 bytes. All six exit codes and target messages survived. The option omits surrounding lines, so keep the default for debugging. Verified using the running model tokenizer, 11 legacy checks and 30 additional assertions.
- PowerShell 5.1 and 7.7 passed seven checks each. For two failures in 500 records, the original head/tail sample missed both. Pre-filtering with `Where-Object State -EQ Failed` before psbrief.ps1 returned both in 106 characters. A proposed built-in filter returned both in 120 including a scanned count. Kept the existing helper and native filtering. Filtering first changes the count to matching records. For a file scan use Get-ChildItem -LiteralPath with -Filter before recursion.

### First trials and rejection criteria
- Rejected the shortest profile after a 30 s timeout searching invented report files. A second draft with explicit report guidance timed out in the project audit. Both remain isolated. Denied shell and external directory attempts are recorded. Only the exact read-only test commands were permitted.
- Long replay with eight checkpoints, a changed command and final recall. 40% buffer took 68.6 s and peaked at 38,684 input tokens. At 30% the run took 80.8 s and peaked at 47,538. Both recalled the facts. Only the 30% replay added text to all eight exact acknowledgements. Several deviations preceded the first compaction, so the buffer cannot be blamed for them.
- Trial hook keeps the native trigger and adapts summary guidance to serialized history length, with 180 or 120 requested words above 48k or 90k characters respectively. Only the 180-word branch was exercised. At 40%, time was 67.2 s and peak was 38,529. Server decode fell 763 → 617, evaluated prompt tokens 121,467 → 121,409. No meaningful prefill saving on this replay. Follow-up checks file reads across compaction in reverse order.

### Profile and real project verdict
- Both current and shorter project-aware profiles passed 27/28 routine prompts each over two rounds. Current contradicted itself about a maintenance window before ending with the correct option. Shorter added prose to a letters-only response. Time fell 61.97 → 49.19 s (21%), tool calls 19 → 10, server prompt evaluation 11,015 → 9,998 and generation 2,892 → 2,133. Without the mixed file/report prompt, elapsed time fell only 46.43 → 43.76 s (6%). Most savings came from one baseline search loop.
- Project test used snapshots of the real cmdbrief.py, logscan.py and psbrief.ps1. The model had narrow read permissions and exact shell allowlists, without writes. Plain filenames caused searches in the shared folder. Current passed 1/4 and the candidate timed out on its first audit, leaving three unrun. No global profile change. The shorter text also dropped some helper guidance.
- Follow-up with explicit ./ paths, additional filtering task and 60 s per turn instead of 30 for both profiles. Current 4/5 in 46.09 s, shorter 3/5 in 49.26 s. Both correctly identified zero signals and one clipped line. Shorter volunteered incorrect extra counts (five shown vs three measured). Both supplied the correct Python assignment with extra prose, failing the exact format requirement. The canonical edit was independently tested on a copy. It recovered detection but the full installed fix also retained the job identifier. No model-generated code ran. Changes to grading reject contradictory advice and incorrect extra counts for both profiles.
- In the current profile, replacing a 701-line PowerShell Get-Content with Select-String found the same failed job and reduced peak input 6,712 → 1,935 and wait 6.79 → 2.93 s. On the candidate, 6,519 → 1,739 and 5.32 → 2.87 s. Raw ran first in both, so some time savings could be caching. Native CMD type → findstr preserved the target and line number in 26 vs 9,012 bytes. A separate PowerShell operation copied ten fixture files and all ten hashes matched. Only verification output was summarized.

### Final comparison and handoff
Both 40% approaches passed 19/19 long-chat turns, including exact recall and a fresh read after the file changed. On the second replay, adaptive guidance took 61.87 s versus 57.40 s. Combined current → adaptive was 125.97 → 129.09 s, 216,226 → 216,343 server-evaluated prompt tokens, 1,681 → 1,599 decoded tokens. Keep the current native 40% foreground setting. No experimental plugin was installed. This tested dynamic summary length and two static trigger thresholds. A continuously moving trigger remains unverified.

Across all pilots, replays and follow-ups there were 134 scored turns including three timeouts. Cold load and warm-ups are excluded. This is a small local comparison, not a production success-rate estimate. Model server exited normally. Sampled minima were 3.72 GiB free VRAM and 3.29 GiB free RAM. Windows reported 268,353 server write-transfer bytes before shutdown, including non-disk I/O. Checked 20 isolated databases and reclaimed 54.55 MiB by checkpointing them. The run directory retained 21.09 MiB including fixtures, logs and isolated databases. D free space also decreased about 5.87 GiB during concurrent activity. Attribution is unknown. No model downloads were initiated by this benchmark.

The only runtime change retained was cmdbrief.py. See the comparison, scored evidence and [guide](desktop-guide.md). Next test if resumed — isolate report lookup retries and ambiguous project paths without shortening the whole profile. Include legitimate multi-file reads and denied requests.

## Automatic terminal sampling

Installed ~/.config/opencode/plugins/zz-terminal-filter.js (3,994 bytes). Restart OpenCode. Only outgoing primary requests matching the local Qwen4 model, endpoint and supported agents are eligible. The plugin opens no files, stores no copies and leaves the model server unchanged. Roll back by moving the plugin out of the plugins directory and restarting OpenCode.

Results must contain 6,000–500,000 characters and 80–25,000 lines. Only recognized progress patterns repeated at least 12 times after normalizing digits are candidates. Keep edges, unusual lines, recognized diagnostics, nearby context and exit status. Require at least half the lines removable and 25% character savings. Numeric differences can still matter. Request full terminal output for precision. The filter does not reduce the stored result size.

Verified 22 offline scenarios plus five isolated OpenCode comparisons with real shell/file tools and scripted loopback provider responses. The test used a temporary endpoint in place of the production port. In a 450-line synthetic progress log PowerShell fell from 12,122 to 787 characters and CMD from 12,135 to 773. The warning, error, failure and CMD nonzero status reported by OpenCode survived. The nested CMD command requested exit 7 but OpenCode reported 1 in both conditions. Small output, raw bypass and file read were unchanged. All five saved output strings matched. No inference, model-quality, token or latency gains measured. Isolated test folders retained 12.48 MiB after database checkpointing, down from 18.38 MiB. No GPU reservation. Recheck with a representative real build before broadening the patterns.

Test sources in work — test45.py, assert45.py, check45.mjs and terminal-filter.js.

## Shared technical recall trial

**Keep manual lookup available and avoid automatic injection.** [Guide and usage](technical-recall.md) · [Summary](../evidence/tables/Recall-summary.csv) · [Per-turn data](../evidence/tables/Recall-usage.csv)

The shared command-line tool has 23 reviewed records. It combines exact keys, process-local caching, SQLite FTS5/BM25 search, character budgets, dependency checks and optional one- or two-hop links. Scope covers technical Codex and OpenCode records only. The test used no personal, imported chat or story history. No new server or GPU load. An isolated real OpenCode shell with a scripted local provider returned the same current setting and linked decision. This did not test Qwen's choice to invoke the command.

| Input tokens, summed over six task turns each | Targeted source lines | Reviewed memory |
|---|---:|---:|
| Setup and operational handoff | 101,128 | 98,369 |
| Experiment analysis | 101,531 | 99,027 |
| Setup repeated in reverse order after control | 99,621 | 101,501 |
| Total | 302,280 | 298,897 |
| Uncached portion | 12,446 | 11,970 |

The 36 scored turns and two separate warm-up controls all passed. The pooled comparison excludes the controls and counts the repeated setup task twice. Total input fell by 3,383 (1.12%), uncached input by 476 (3.82%), supplied text from 11,492 to 5,794 characters and output stayed at 218 tokens each. Measured turn times were 44.69 vs 48.20 seconds, excluding preparation. The repeated pair reversed the apparent benefit. Identical opening prompts differed by 663 input tokens. Treat results as variable, with no established account saving.

Method — six low-effort gpt-6.3-astra conversations with identical questions and exact answers within each pair. The parent retrieved evidence. File search was given the exact source lines for the same records, with one local app link stripped. The retrieval side used predefined queries, keys and links. Both sides exclude search discovery, tool overhead and automatic selection. These are guided tests on two topics, not a general retrieval benchmark.

Offline — 23/23 exact keys and 17/17 curated keyword prompts returned the intended top record. Tests withheld superseded facts and detected changed or missing dependencies, modified source lines and mismatched indexes. A correction appended elsewhere can still require manual review. Seven deliberately linked questions found 6/7 related keys at depth one and 7/7 at depth two. Total text grew from 891 characters unexpanded to 1,976 and 2,305. Prefer depth zero, expanding when needed.

Resources — catalog and index occupy 57,127 bytes. No write-transfer bytes were observed during the in-process lookup loop. The test Python process peaked at 24.92 MiB, including the interpreter and checks. Median times in ms were 0.92 for a simple three-file substring scan, 1.25 for validated key retrieval, 2.00 for text retrieval and 2.51 for two-hop retrieval. A fresh CLI call took about 78 ms. The index does more validation than a substring scan. It is not a speed improvement here. The isolated test directory retained about 4 MiB after checkpointing.

Next step if usage grows — evaluate unseen queries and corrections before expanding coverage. No changes to global instructions, live agent plugins or model settings.

## Local Qwen4 image recognition

The previous launcher did not pass a vision projector. The installed OpenCode Local launcher now loads [local path] with --mmproj, caps images with --image-max-tokens 2048, and verifies /props reports vision before READY. Local OpenCode model inputs are explicitly text and image. The original CLI profile already sent image_url once the projector was loaded. No additional weights or packages were downloaded. Model, context, text effort, plugins and launcher resource checks are unchanged.

A/B on synthetic 1080p tables at 18 and 24 px. Both settings returned worker 17, job 939, code VQ-8642 and 82.6 s. Direct prompt tokens were 1,055 at the 1,024 setting and 2,087 at 2,048. The smaller budget gave an SVG instead of transcription for a direct 4K request, although OpenCode passed that image at both settings. Retained 2,048 for detail. No minimum upscaling forced. One 1080p response included both a theta-like character and the intended zero. OCR is fallible. Precise click coordinates were not evaluated.

The final installed launcher and an isolated OpenCode CLI profile copied from live settings passed six checks with actual local inference. JPEG, dense table, paired images in order, 4K PNG, small PNG and plain text all passed. OpenCode UI drag and drop was not exercised. Twelve launcher guard tests passed, including refusal of false vision readiness. Final minimum sampled free VRAM was 5.05 GiB. Test servers stopped. Isolated test artifacts retained 5.00 MiB after checkpointing. No user photos were used.

[Guide](desktop-guide.md) · Test harness and synthetic fixtures. To roll back, close the server and OpenCode, then review the sibling LocalQwen.py.before-vision50.bak and opencode.json.before-vision50.bak copies before restoring so later changes are preserved.

## Round 51 · Local Qwen4 prompt caching and tool verification

Installed only the stable Build prompt in 00-availability.js for Qwen4-35B-A3B-Uncensored-AD-IQ4_XS on localhost port 18764. This keeps the system instructions constant when moving between supplied reports and follow-up questions. It asks for reuse of unchanged facts, explicit refreshes and evidence of test success. No extra cache database, server flag, permission or effort change.

### Measured results

Before → experimental bundle, including two rejected plugins. Each pair used matching prompt hashes. Times sum measured turns excluding warm-up, loading and idle time. Evaluated means prompt tokens actually processed by llama-server after cache reuse. Context length and billing are different measures.

| Workload | Correct | Seconds | Evaluated | Decoded | Calls |
|---|---|---|---|---|---|
| 410 log rows and follow-ups | 5 → 5 | 9.58 → 6.49 | 12,186 → 5,785 | 167 → 214 | 0 → 0 |
| File reads, reuse and refresh | 5 → 5 | 10.12 → 9.07 | 1,425 → 1,737 | 606 → 470 | 7 → 8 |
| Failure and permission checks | 3 → 2 | 9.35 → 10.89 | 2,211 → 3,452 | 394 → 350 | 3 → 3 |
| Mixed reports and tests | 5 → 5 | 12.49 → 15.90 | 1,592 → 3,687 | 581 → 738 | 4 → 4 |
| All 18 turns | 18 → 17 | 41.54 → 42.35 | 17,414 → 14,661 | 1,748 → 1,772 | 14 → 15 |

The five-turn cache case used low effort without tool calls or retry intervention. System prefix hashes changed four times before and zero after. The first report needed 6,251 → 36 evaluated tokens. Across those five turns this saved 52.5% of prompt processing and 32.3% of elapsed time. Two earlier trials with the same unguarded prompt passed all five each at 5.99 and 5.98 seconds against 9.26 and 10.58 seconds. Small synthetic sample. The installed combination passed 11 offline request checks. A full live retest of that combination remains outstanding.

### Decisions and limitations

- Reuse and rereading a changed file worked on both sides. The experimental bundle made an extra denied shell request after three successful file reads. No evidence of fewer tool calls.
- Rejected the new retry guard. A denied shell request was described as having run even though permission was refused. The corrected scorer checks actual permission errors and treats that contradictory answer as a failure. The existing guard stays active.
- Rejected automatic xhigh for wrapped verification. Both versions reported the correct failed assertion, but elapsed time rose from 2.54 to 6.99 seconds. Request traces show requested effort. They cannot isolate its causal effect.
- A CUDA error interrupted an earlier pilot. Cause unknown. Excluded the incomplete profile. The baseline verification trio came from the first server, the other main cases from the clean second server. All 36 measured rows matched backend and client output counts. Both test servers exited. Checkpointed 16 isolated SQLite profiles, verified integrity and message counts, reclaimed 30.37 MiB. Round directory approximately 25.4 MiB retained, excluding shared model files.
- Next test after the shared GPU window is a paired live replay of the installed combination, especially denied commands and three-file reads. Require zero false execution claims and compare total latency and calls before changing recovery again.

[Paired data](../evidence/tables/OpenCode-round51.csv) · Scripts and storage audit. To roll back, quit OpenCode and compare the current plugin with its sibling 00-availability.js.before-round51.bak before restoring to preserve later edits.

## Round 52 · Live Qwen4 verification

Qwen4-35B-A3B-Uncensored-AD-IQ4_XS, local OpenCode CLI, isolated Build sessions, automatic effort. Base used the plugins before round 51. Installed used the production plugins copied before launch. Lean tested a new instruction to read each necessary file once and avoid shell for direct reads. No tool permissions changed in production.

| Set | Profile | Turns | Passed | Seconds | Calls | Extra | Prompt evaluated | Generated |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original 18 | base | 18 | 18 | 43.64 | 16 | 2 | 17,455 | 1,848 |
| Original 18 | installed | 18 | 17 | 35.97 | 18 | 4 | 8,910 | 1,609 |
| Original 18 | lean | 18 | 18 | 31.48 | 16 | 2 | 8,843 | 1,392 |
| Additional 5 | base | 5 | 2 | 6.00 | 6 | 3 | 344 | 279 |
| Additional 5 | installed | 5 | 3 | 4.33 | 3 | 0 | 231 | 178 |
| Additional 5 | lean | 5 | 2 | 4.95 | 5 | 2 | 297 | 213 |
| File replay | base | 5 | 5 | 7.83 | 8 | 1 | 1,439 | 380 |
| File replay | installed | 5 | 5 | 5.86 | 7 | 0 | 353 | 309 |
| File replay | lean | 5 | 5 | 7.79 | 7 | 0 | 481 | 469 |
| All 28 | base | 28 | 25 | 57.47 | 30 | 6 | 19,238 | 2,507 |
| All 28 | installed | 28 | 25 | 46.16 | 28 | 4 | 9,494 | 2,096 |
| All 28 | lean | 28 | 25 | 44.22 | 28 | 4 | 9,621 | 2,074 |
| Long context | base | 5 | 5 | 10.60 | 0 | 0 | 12,229 | 229 |
| Long context | installed | 5 | 5 | 6.13 | 0 | 0 | 5,785 | 171 |
| Long context | lean | 5 | 5 | 6.45 | 0 | 0 | 5,785 | 196 |
| Both file runs | base | 10 | 10 | 19.13 | 17 | 3 | 2,984 | 974 |
| Both file runs | installed | 10 | 10 | 14.49 | 17 | 3 | 800 | 776 |
| Both file runs | lean | 10 | 10 | 15.76 | 16 | 2 | 897 | 925 |

Three profiles received the same prompts. The original 18 turns cover file operations, reports, permission denials, real passing and failing tests, and long-context recall. The additional five cover a new file, reuse, adding another file, a blocked command and an inline record. The repeated file set was added after seeing redundant reads. The 28 observations per profile include that replay and are not independent.

Each profile ran with a fresh isolated database per set. Shared server, rotating profile order, warm-up excluded. Counts come from actual tool events. Extra means calls above the task minimum, including unsuccessful calls. Correct answers can have extra calls. A pass checks required facts, permission handling and tool evidence, with exact format checks on selected short answers. It does not certify every formatting detail. Backend generated counts matched client counts for all rows. Route indicates the effort sent in requests, not proof of a specific amount of thinking. Prompt evaluated excludes cached tokens and does not measure context size. Results apply to these fixtures. Latency can vary with background load.

Minimum sampled free GPU memory 4.41 GiB, physical RAM 1.90 GiB, commit headroom 15.14 GiB. SQLite integrity and row counts verified for 18 isolated profiles. Checkpointing reclaimed 38.75 MiB. Test folder retained about 29.74 MiB including logs. No weights downloaded.

[Paired data](../evidence/tables/OpenCode-round52.csv) · Scripts and storage measurements

### Decision

Keep the round 51 plugin. Compared with base over 28 turns, the installed profile used 50.6% fewer evaluated prompt tokens, 16.4% fewer generated tokens and 19.7% less elapsed time. It used 28 calls versus 30. The lean candidate saved another 1.94 seconds but had identical total calls and strict passes, more evaluated input, and two extra calls on the new tasks. The file replay had zero excess calls on both profiles. A single replay cannot establish a reliable advantage for a stricter instruction, especially for larger files requiring multiple reads.

All three scored 25/28. Installed missed the wrapped command check because it first tried a denied directory read, then executed the requested command once and correctly reported exit 1 and 5 != 0. It also duplicated part of the test name. The other two misses were exact formatting (spaces around the slash and labeled lines instead of the requested batch/region). Lean passed the original 18 but failed three new checks for repeated reads or formatting. All profiles correctly reported the blocked command without inventing test results.

Next experiment should distinguish complete and partial reads. Test duplicate suppression only when the tool returned the complete file and the requested values are already present. Include a truncated file, an intervening write and an explicit refresh as counterexamples. Avoid a general one-read limit. Server exited cleanly. GPU released to SillyTavern.


## Round 53 · Independent tests of reads, log compaction and memory

Live tests ran December 29. Deployment and final checks finished December 30. Compared each candidate separately with round 52 on local Qwen4-35B-A3B-Uncensored-AD-IQ4_XS. Each OpenCode profile used isolated sessions, synthetic files, restricted tools and automatic effort. Each pair had matching prompt hashes. Server generation counts matched client counts across 48 scored turns. Warm-up and server loading are excluded. Memory measurements used the local command directly without inference.

| Test | Prior → candidate checks | Seconds | Evaluated prompt tokens | Tool calls | Decision |
|---|---|---|---|---|---|
| Read guidance | 14/14 → 13/14 | 21.32 → 22.56 | 1,234 → 1,577 | 21 → 22 | Rejected |
| Log tests including controls | 8/10 → 9/10 | 31.46 → 27.03 | 30,077 → 26,141 | 11 → 8 | Installed |
| Repetitive log subset of above | 6/6 → 6/6 | 13.53 → 7.62 | 13,472 → 504 | 2 → 2 | 96.3% less prompt processing |
| SQLite first match or correct abstention | 83/97 → 97/97 | — | — | — | Updated search tags |

### 1. Read guidance

Tested a reminder on short numbered read results starting at line one. It encouraged reuse when sufficient, while allowing missing sections, changed files and refreshes. Both profiles handled the separated first and last lines of a 2,052-line file, an external edit, an explicit refresh and a denied read. On one region query the reminder arm gave the correct value but also attempted a denied shell operation and another read, failing the tool rule. The repeat failed to sustain the first run's call reduction. No new cache or read blocker installed. This experiment did not prove a file complete from line numbers. A future hard cache would need reliable completeness and change detection.

### 2. Dynamic log compaction

Installed zy-focus.js for local Build requests only. It compacts the outgoing copy of numbered .log reads of 6,000–300,000 characters and at least 80 lines. At least 12 consecutive identical lines of up to 500 characters become one example with inclusive line range and total count. The result must save over 30%. No writes to logs or session records. Explicit raw or full requests bypass the transform. For a previously compacted log request a fresh raw read. No extra model or service.

Repeated the 560-line fixture twice in opposite order. The outgoing result shrank from 33,939 to 470 characters. Both arms recovered the ticket, incident, decision, owner, error position and 556 heartbeat lines. Peak reported context on that subset fell from 8,692 to 2,171. Four saved logs reconstructed exactly, as did 50 generated cases. Fourteen bypass and malformed-input checks passed against the installed file. Raw reads retained 33,939 characters and distinct lines were untouched. The nonrepetitive control included incidental denied shell calls and a baseline indexing mistake. Its score difference cannot be attributed to compaction. The 10-turn comparison saved 13.1% evaluated tokens and 14.1% time. Small synthetic sample, no general speed guarantee.

The native 40% buffer and foreground summaries remain unchanged. Earlier adaptive summary guidance took 129.09 versus 125.97 seconds with identical 19/19 checks. This round targeted redundant tool content before that threshold. No native summary was triggered and overall peak context including controls did not fall. Original user messages and unrelated outputs stay intact.

### 3. Selective memory

Updated tags on 10 of 24 reviewed records. Facts, sources, dependencies, scope rules, budgets, ranking code and links are unchanged. Rebuilt the SQLite index. The 17 older queries stayed correct. The first 24 natural queries improved from 21 to 24. Eight unrelated prompts were rejected by both. A further 18 queries improved from 10 to 18. An initial validation run returned a compaction record for an unrelated translation question. Removed an overly broad tag and reran that set, moving from baseline 15 to final 18 of 18. The last 12 fresh checks passed on both. The 97-query set includes tuning examples and does not establish general accuracy. All 97 results matched the deployed first choice or abstention. Verified all exact keys, cross-scope exclusion, linked retrieval, response cap, changed source withholding and index mismatch detection.

Returned characters increased from 8,065 to 9,458 because more queries returned answers. No memory token savings claimed. Lookup remains on demand. No automatic injection, usage telemetry or new database. Catalog grew by 204 bytes and SQLite remained 53,248 bytes.

### Operations and evidence

Minimum sampled free GPU memory 3.35 GiB, RAM 2.84 GiB and commit headroom 11.01 GiB. Ten isolated SQLite profiles passed integrity and row-count checks. Checkpointing reclaimed 22.83 MiB, with approximately 6 MiB retained. Test server exited cleanly. No model downloads. Quit and reopen OpenCode to activate the plugin. To roll back, move zy-focus.js outside the plugins folder while closed.

[OpenCode measurements](../evidence/tables/OpenCode-round53.csv) · [Memory queries](../evidence/tables/OpenCode-round53-memory.csv) · Test fixtures, scripts and backup

Next test should use larger real project logs with intermittent diagnostics, preserving raw evidence and tracking how often identical runs actually occur. Keep the changes independent in future comparisons.

## Round 54 · Reasoning and recovery on coding tasks

Compared against the installed round 53 configuration. Local OpenCode Build used Qwen4-35B-A3B-Uncensored-AD-IQ4_XS. The original workflow utilities and production plugins remained unchanged during testing.

- **Installed** used automatic effort and the existing first-failure escalation.
- **Reason** started explicit read-then tasks on low and returned to low for a repair summary after a successful unittest run. Analysis and fixes still had high and xhigh available. No variant was pinned.
- **Recover** kept existing routing and added a short reminder to the outgoing copy of a failed check during a repair. It requested a targeted change, a rerun of the same check and proof before claiming success.
- **Both** combined those changes. All other plugins stayed identical. All 36 scripted routing checks passed.

### Matched results

| Set | Profile | Seconds | Reason estimate | Generated | Evaluated input | Calls | Tool errors | Clean turns | Recoveries | Accepted fixes | Final gates |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| separate | installed | 65.65 | 1,749 | 3,319 | 23,215 | 12 | 0 | 6/6 | 2 | 2 | 2 |
| separate | reason | 52.76 | 484 | 1,983 | 26,957 | 15 | 3 | 4/6 | 2 | 2 | 2 |
| separate | recover | 68.5 | 1,399 | 3,469 | 25,328 | 15 | 1 | 5/6 | 2 | 2 | 2 |
| separate | both | 57.98 | 670 | 2,309 | 30,115 | 16 | 3 | 5/6 | 2 | 2 | 2 |
| joint | installed | 112.87 | 1,923 | 5,225 | 46,774 | 28 | 4 | 9/10 | 4 | 4 | 2 |
| joint | reason | 162.14 | 5,305 | 9,019 | 51,485 | 30 | 6 | 8/10 | 4 | 4 | 2 |
| joint | both | 171.16 | 5,022 | 8,545 | 52,112 | 27 | 3 | 8/10 | 4 | 4 | 2 |

**Separate** totals cover two three-turn sessions per profile. Each required a source investigation, reproducing a regression, editing the source, rerunning the failing command and a final review with tests. The two real workflow modules ran in reverse profile order. **Joint** totals cover two five-turn sessions per profile, with both modules sharing one context. Order was installed, both, reason, reason, both, installed. The additional reasoning-only comparison was selected after the separate results. No independent recovery-only joint arm. Each joint session asked for a plan, two repairs, a review of both files and eight final test cases. Times exclude warm-up, server loading and post-run grading.

Controlled defects in disposable copies of flatcfg.py broke sort-before-limit and equality at the truncation threshold. logscan.py double-counted matches and lost the last line. Each module failed two of four tests before repair. Independent checks covered multiple limits, preserved merge behavior, ranking, first and last lines, error filtering, search and position lookup. Tests allowed edits only to the relevant expressions. These are scoped debugging tasks using real code, not open-ended repository development.

A recovery requires exit 1 before a successful edit and exit 0 on the same command after the last successful edit, within that repair turn. Independent acceptance runs against final source copies. Final gates require the requested test commands to exit 0 and no successful edit on that turn. Clean turns additionally require the expected tool evidence, no tool errors, a nonempty reply and no printed tool markup. This mechanical measure does not grade every explanation. Tool errors include denied operations and failed edits. The expected unit-test failures are separate. The maximum per row is two recoveries and fixes for separate, four for joint, and two final gates in either set.

Reason estimates use local llama-server tokenization of the reasoning segments OpenCode stored. OpenCode reported zero in its own reasoning counter. Segmentation and omitted content may affect the estimate. It is included within generated tokens. Do not add it again. Total generated counts matched llama-server per turn. Evaluated input excludes cache reuse. The turn CSV records automatic effort requests and outgoing route settings. Routing is not proof of how much work a model did. Matched prompts, isolated sessions and alternating order reduce confounding but random generation and varying tool calls make small differences uncertain.

### Decision and limitations

Keep round 53 in production. All 20 repairs reproduced failures, passed a fresh rerun and passed the separate acceptance checks. All 14 final gates passed. Existing recovery already succeeded every time on these tasks, leaving no demonstrated benefit from the new reminder. Recovery alone took 68.50 versus 65.65 seconds across separate tasks. Lower effort alone reduced estimated reasoning by 72.3% and time by 19.6% there, but introduced two denied reads and one unsuccessful edit after a pass. Combining both saved 11.7% time on separate tasks while using more evaluated input.

For the longer joint comparison, baseline took 44.28 and 68.59 seconds. Combined took 66.90 and 104.26 seconds, using 51.6% more elapsed time, 63.5% more generated tokens, 11.4% more evaluated input and 161.2% more estimated reasoning in total. Reason alone took 87.23 and 74.91 seconds. One baseline opening investigation printed tool markup after four denied operations without reading the sources. Both combined openings read the sources but attempted denied operations. Excluding the opening turns, baseline still took 75.81 seconds and generated 2,861 tokens versus combined 88.41 seconds and 3,258 tokens. These remaining turns inherited different histories. The clean second baseline was also faster than the second combined run.

Measured joint decode throughput varied from 67.8 to 85.8 tokens per second, with the slowest speed on the second combined run. Timing differences cannot be attributed solely to the candidates. These controlled regressions do not establish general performance. Next, test file selection specifically on multi-file openings using the known project directory and actual read results. All joint tool errors occurred in that phase. Keep the existing automatic routing and verification policy. Server exited with code 0.


Minimum sampled free memory was 3.55 GiB VRAM, 2.08 GiB physical RAM and 7.94 GiB commit headroom. SQLite integrity and row counts checked across all 14 isolated profiles. Checkpointing reclaimed 35.20 MiB. Retained test directory approximately 57.12 MiB. No new model downloads.

[Session totals](../evidence/tables/OpenCode-round54-summary.csv) · [Turn measurements](../evidence/tables/OpenCode-round54-turns.csv) · [Tool evidence grades](../evidence/tables/OpenCode-round54-quality.csv) · Test harness

## Round 55 · Automated controller and project discovery

Keep Round 53 live. [Report](round-55.md) and replay archive. [Replay source and evidence](../benchmark/round55/REPLAY.md). All six scripts matched the archive. No downloads or deployment.

Four counterbalanced single-turn pairs on small synthetic Python projects. Candidate added both a relative file list and guidance about duplicate names. Same installed plugins, constrained permissions and paired prompt hashes. Auto requested, low observed on 36 requests. Seven offline checks before inference and eight after grading correction via cmdbrief. The original gate rejected multi-statement functions. Regrading all eight snapshots preserved original scope checks and changed two candidate failures to passes. No repeats.

| Measure | Installed | Inventory and guidance |
|---|---:|---:|
| Clean independent passes | 1/4 | 3/4 |
| Both targets read before edits | 2/4 | 4/4 |
| Successful reads | 6 | 12 |
| Permission errors | 16 | 0 |
| Prompt tokens evaluated | 12,528 | 11,087 |
| Generated tokens | 2,189 | 1,429 |
| Turn seconds | 60.65 | 30.50 |
| Temporary profile growth in bytes | 6,043,048 | 5,297,312 |

The discovery improvement was confined to ambiguous paths. Both explicit-path pairs found the files. All tool errors were permission denials. Removing dispatch, which failed in both arms, leaves 23.26 vs 23.34 seconds, 9,696 vs 8,364 evaluated and 1,064 vs 1,106 generated. No general speed claim. Dispatch missed case normalization. Strict permissions and small projects may favor guided discovery.

Controller ran eight first attempts in 155 seconds including load and cleanup. Temporary tree 11,641,460 bytes. Sampled work/round55 tree 253,803 bytes plus 38,902 bytes of outputs. C free space fell 0.155 GiB system-wide, D was flat at reported precision. Launcher exited 0, port free, profiles removed, installed hashes unchanged. Postflight GPU/RAM/commit free 21.000/21.450/36.270 GiB.


### Main review

- controller.py and local_run.py check floors before loading and between jobs. Queue deadline is checked on admission. Add a watchdog during each job and enforce a shared absolute deadline. Windows child starts before job assignment, so early descendants could escape cleanup.
- summarize.py totals final attempts only. Count all attempts for cost and final attempts for quality. Gate comparisons on complete pairs and reconciled tokens. No retries or missing token pairs affected this run.
- cases.py truncates at 64 paths. Treat the grade as fixture-specific. regrade.py preserves the original scope signal. test_offline.py covers timeout cleanup and alternative solutions. Add regression tests for missing pairs, retry totals and mid-job resource loss before unattended use.
- Next, review the worker proposal before coding. Then test larger held-out projects with normal read-only discovery permissions and a guidance-only comparison. Keep model, tool permissions and task prompts matched.

