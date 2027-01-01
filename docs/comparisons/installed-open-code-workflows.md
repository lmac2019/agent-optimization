# Combined OpenCode workflow screen

Six small maintenance tasks compared Seppia and llama.cpp through the installed OpenCode stack. The same OpenCode version, installed guidance, five plugins, Qwen4 Uncensored v6 Low, tools and task inputs were used. Each task started a fresh session. Both engines used the same authenticated loopback endpoint serially.

| Measure | Seppia | llama.cpp |
| --- | ---: | ---: |
| Completed workflows | 6/6 | 6/6 |
| Functional under the fixture grader | 5/6 | 6/6 |
| Clean under the full workflow gate | 1/6 | 0/6 |
| Failed check recovered to passing | 5/6 | 6/6 |
| Total attempt seconds | 85.959 | 266.726 |
| Model turn seconds | 79.040 | 259.487 |
| Verified Low requests | 44 | 87 |
| CLI-reported uncached / cached input tokens | 34,228 / 186,997 | 52,139 / 725,594 |
| CLI-reported generated tokens | 6,043 | 15,050 |

Independent replay reproduced all 12 grades. In five pairs where both outputs were functional under the grader, Seppia’s median paired attempt time was 19.739 s lower. No pair met the clean workflow gate on both engines. Model turn times exclude the separate warmups of 0.411 s and 52.533 s. The already-loaded Seppia process ran first, and the temporary llama.cpp process ran second. Fixed order and warm-state differences limit causal attribution. Token counts are the CLI’s reported fields, and engine-internal compute was outside the measurement.

Both arms preserved file scope and read the required production files before editing. The checker script was outside the isolated read allowlist. Reads of that script accounted for four Seppia and nine llama.cpp read errors. The harness rejected other unapproved tool requests as well. The single Seppia fixture rejection involved a helper added to code checked by a single-function structural allowlist. These details limit the interpretation of both the functional and clean scores.

The terminal filter worked on both engines. A verbose checker emitted 180 repeated heartbeat lines, and the model-facing requests typically retained around seven or eight per check. No compaction occurred in these short sessions. Remaining context after long-session compaction is untested.

The temporary llama.cpp router exited cleanly. The previous Seppia setup was restored and verified. Installed configuration and plugin hashes matched before and after.

## Proposed follow-up for review

- For a future comparison, allow native reads of the trusted synthetic checker while preserving its immutability and the exact one-command shell rule. Verify the permissions offline.
- Review a bounded way to accept safe local helper functions in the synthetic grader. Keep process limits and the independent behavioral and scope checks. Report any scoring change prospectively.
- Treat long-session compaction as a separate bounded check. Record trigger threshold, summary output cap, immediate resumed input size and next-turn completion.
