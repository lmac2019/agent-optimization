# Windows OpenCode tool comparison

**Recommendation.** Keep the installed terminal filter and logscan for noisy logs. Skip broad RTK adoption. Consider direct RTK only if large, summary-only Git reviews are common enough to justify a separate local Qwen comparison.

## Matched results

Median UTF-8 bytes and wall milliseconds across three runs. Raw and RTK timings include command startup and capture. The terminal hook timing covers only its in-process transform of the same captured output.

| Workload | Raw bytes / ms | RTK bytes / ms | Terminal hook bytes / ms | Exit |
| --- | ---: | ---: | ---: | ---: |
| Default Git status | 3,143 / 49.30 | 3,144 / 114.70 | 3,143 / 0.19 | 0 |
| Git status with all untracked files | 3,143 / 47.15 | 2,889 / 75.92 | 3,143 / 0.16 | 0 |
| Default Git diff | 638 / 44.48 | 620 / 99.95 | 638 / 0.10 | 0 |
| Git diff with 25 lines of context | 2,930 / 43.95 | 1,768 / 98.30 | 2,930 / 0.08 | 0 |
| Git diff whitespace check | 72 / 43.27 | 72 / 69.39 | 72 / 0.03 | 2 |
| Git diff with change-sensitive exit | 638 / 44.65 | 638 / 69.97 | 638 / 0.03 | 1 |
| Git invalid revision | 47 / 41.22 | 47 / 70.77 | 47 / 0.08 | 128 |
| Noisy build with stderr diagnostics | 20,503 / 40.67 | 20,503 / 63.31 | 826 / 0.65 | 7 |
| Short clean Git log | 19 / 42.94 | 19 / 73.44 | 19 / 0.02 | 0 |

- **Git.** RTK matched all 27 exit codes and required evidence checks. Both status formats retained all 101 untracked fixture paths. The extended diff shrank 39.7% and retained both edits. It omitted requested-width context, including `row 055 original payload`, recoverable from the saved raw fixture. RTK recall was outside this screen. Treat exact-context and patch workflows as ineligible. Default status grew by one byte and default diff shrank 2.8%. RTK added 23–65 ms to every matched command median.
- **Logs.** The installed hook reduced the noisy build by 96.0% and preserved the error and warning. Its raw bypass returned the original bytes in all three replays. RTK used explicit passthrough for this generic Python command. `cmdbrief --signals-only` returned 110 B in 117.35 ms, kept exit 7 and the primary error, and omitted the warning three times. `logscan` returned both diagnostics and line numbers in 185 B and 76.76 ms from the saved log. Its own exit 0 indicates a successful scan. The source process exited 7.
- **Coverage.** Nine workloads shared one synthetic checkout. All 90 captured outputs were independently checked and all 30 workload/arm groups were byte-stable. The hook replay imported the exact installed file and invoked its registered request handler without a network request. Actual hook loading in the launcher, live Qwen tokens and latency, peak RAM, and other RTK command families remain unmeasured.

## Provenance and isolation

- RTK 1.4.0 Apache-2.0 Windows x64. ZIP 6,153,146 B, executable 16,182,272 B, and isolated SQLite history 81,920 B. The archive matched published SHA-256 `21b784caca5ade58b7db59ef91cd57d6ba453fe16f4416d47351526b0f65ae37`. RTK confirmed telemetry blocked. The final run tree used 485,875 logical bytes including evidence. [Official release assets](https://github.com/rtk-ai/rtk/releases/expanded_assets/v1.4.0)
- Windows RTK originally created a history database inside the synthetic checkout. The final run pinned RTK config, data, and database paths outside the fixture and verified the checkout remained unchanged. The first two runs are retained as diagnostics. Use only `screen-03` for matched results.
- Git 2.54.0.windows.1, Node 25.2.1, Python 3.13.5. The actual launcher references a CLI whose Windows file metadata reports OpenCode 1.4.4. The subsequent loopback test confirmed version 2.6.7 at runtime.
