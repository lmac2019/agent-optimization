# OpenCode mock gate and extended RTK screen

**The mock gate passed. RTK did not qualify for a Qwen run.** The launcher CLI reports OpenCode 2.6.7 at runtime. Its Windows file metadata reports 1.4.4, which caused the earlier version discrepancy.

## Actual launcher and installed plugins

The harness resolved the CLI path directly from the launcher and copied all five installed plugins byte-for-byte into an isolated profile. The exact shell allowlist contained only `Get-Content -LiteralPath fixture-build.log`. A deterministic loopback response supplied that one call. Both server-mode turns exited 0, completed the tool call, and emitted the final sentinel. Each turn sent exactly two requests to the mock.

| Turn | Tool bytes received by mock | Evidence received by mock | Effort |
| --- | ---: | --- | --- |
| Diagnose the synthetic failure | 721 | Sample marker and diagnostic | xhigh, thinking on |
| Request raw output | 21,012 | Diagnostic and late progress | low, thinking on |

The saved tool result retained the diagnostic and late progress in both cases. Runtime sampling removed 96.6% of the outgoing tool bytes for this fixture. The first standalone attempt reached the mock in both turns but timed out before the CLI returned. The reviewed server-mode pattern completed both. The mock listener and owned OpenCode service were released after the run.

## Extended offline screen

RTK 1.4.0 Apache-2.0, three repeats per workload. Real Git used its default diff context. The native test used `npm run test` with Node's built-in test runner and no dependencies. The installed terminal hook replayed the same captured output and preserved it byte-for-byte in all 15 samples. Command timings below include startup and capture. Hook processing alone took 0.09–0.68 ms by workload median.

| Workload | Raw bytes / ms | RTK bytes / ms | RTK result |
| --- | ---: | ---: | --- |
| Default diff, seven source files | 98,966 / 58.51 | 24,095 / 122.01 | Kept 83 of 245 added lines and missed late evidence in five files |
| Staged diff, seven migrations | 113,204 / 53.32 | 27,390 / 140.82 | Kept 83 of 245 added lines and missed late evidence in five files |
| Git log, subjects | 9,881 / 51.60 | 1,183 / 70.94 | Omitted two required older subjects |
| Git log, commit body | 9,881 / 52.99 | 1,183 / 70.13 | Omitted the required body evidence |
| Native npm test, one late failure | 11,470 / 607.92 | 10,817 / 603.31 | Kept the failure and exit 1. Saved 5.7% of bytes. Paired latency ranged from 58.14 ms faster to 25.34 ms slower |

All exits matched, including exit 1 for all three npm runs. Both Git diffs contained actual added and removed lines. RTK labeled the output as truncated. The full Git diff bytes were measured before OpenCode's own output limits. The offline screen did not measure model tokens or end-to-end latency. The two Git log rows use the same 45-commit fixture and command with different evidence checks.
