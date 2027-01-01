# Round coverage

This register covers every ID from 00 through 55. A documented round has an explicit number in the tracker or a labeled evidence set. Unmapped rounds may correspond to preserved experiments. Their original number could not be verified from the reviewed material.

| Round | Status | Topic | Evidence |
| --- | --- | --- | --- |
| 00 | Documented | Baseline and migration | Tracker, benchmark.csv, model-requests.csv |
| 01 | Documented | Log triage | Tracker, log-measurements.csv, scanner and tests |
| 02 | Documented | CLI and desktop migration | Tracker, Qwen4-comparison.csv |
| 03 | Documented | Bounded shell output and tool limits | Tracker records search tests and an open limit test |
| 04 | Documented | Response style | Tracker, Profile-comparison.csv |
| 05 | Documented | Native compaction | Tracker, Persistent-summary.csv and Compaction-matrix.csv |
| 06 | Documented | External command filters | Tracker research shortlist |
| 07 | Documented | Third-party compaction | Tracker research and rejection notes |
| 08 | Documented | Memory retrieval proposal | Tracker proposal |
| 09 | Documented | Automatic effort | Tracker, request hook and route checks |
| 10 | Documented | Weights and model evidence | Tracker records source links and recorded hashes |
| 11 | Documented | Storage and desktop baseline | Tracker, storage checker and aggregate tables |
| 12 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 13 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 14 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 15 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 16 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 17 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 18 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 19 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 20 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 21 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 22 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 23 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 24 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 25 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 26 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 27 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 28 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 29 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 30 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 31 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 32 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 33 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 34 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 35 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 36 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 37 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 38 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 39 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 40 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 41 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 42 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 43 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 44 | Documented | Matched optimization trials and command-output clipping | Tracker, labeled Round44 tables and experiment source |
| 45 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 46 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 47 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 48 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 49 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 50 | Unmapped | Unverified | No verified per-round mapping or independent evidence |
| 51 | Documented | Prompt caching and tool verification | Tracker, OpenCode-round51.csv and reliability51 source |
| 52 | Documented | Live verification | Tracker, OpenCode-round52.csv and routing52 source |
| 53 | Documented | Read guidance, log compaction and selective memory | Tracker, OpenCode-round53 tables and focus53 source |
| 54 | Documented | Reasoning and recovery | Tracker, OpenCode-round54 tables, repair54 source and replay fixtures |
| 55 | Documented | Controller and project discovery | Report, per-job evidence, replay code and eight source snapshots |


## Preserved experiments without verified round attribution

The [optimization history](docs/optimization-history.md) retains the experiment sequence and limitations. The measured series include small local workers, multi-file delegation, single-model filtering, routing between filters, exact output, retry protection, reasoning variants, adaptive effort, persistent compaction, read guidance, launcher pressure, terminal sampling, selective recall and vision. Filenames such as `vision50` are useful leads but are insufficient to establish round attribution.

[Installed OpenCode workflow comparison](docs/comparisons/installed-open-code-workflows.md) preserves the aggregate outcomes, timing and scope of six matched v6 Low maintenance tasks per engine.

Research and proposals are marked as such in the tracker. A preserved aggregate table does not imply that a full replay, raw record or independently verified outcome is available for that round.
