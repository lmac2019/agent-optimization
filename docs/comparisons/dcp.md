# DCP 3.2.2 offline follow-up

**Initial screening only.** [DCP follow-up](dcp.md) and [memory and retrieval follow-up](memory-context.md) supersede the initial blockers below. Windows OpenCode 2.6.7 completed two native turns per arm in separate disposable profiles. The synthetic provider recovered an exact case ID and earlier error code after the native compression tool replaced the original record. The earlier error code was fixture text. The provider generated the summary deterministically from item values it observed in the request.

| Complete provider request body | Baseline | DCP |
| --- | ---: | ---: |
| Turn 1 before read | 3,188 B | 9,841 B |
| Turn 1 after read | 31,623 B | 38,281 B |
| Turn 2 before tool | 31,784 B | 38,456 B |
| Turn 2 after tool | 32,069 B | 10,612 B |
| **Four-request total** | **98,664 B** | **97,190 B** |

DCP reduced the final request by **66.9%** and the full trace by **1.5%**. Complete bodies include the tool schemas and summary. The compact JSON sizes were 936 B for the baseline schemas, 5,422 B for the DCP schemas per request and 148 B for the retained DCP summary message. Both arms read the same incident record in turn one. Turn two used a short control receipt in baseline and `compress` in DCP, with one native tool completion per turn.

DCP tags were present in provider messages and appeared four times in the second turn’s CLI JSON event trace. The CLI assistant answer text contained zero tags across all four turns. The desktop display and live model tag behavior remain unmeasured. The offline result makes a bounded live comparison technically feasible after authorization. Defer it for this workload given the 1.5% complete-trace difference and the remaining questions about model-generated summary fidelity, schema cost in tokens and interaction with native compaction.

The initial fixtures encountered the Windows read permission matcher and a shell-path timeout. The verified run used the native `read` schema and fixture-scoped path spellings. Separate loopback endpoints served all inference requests. The official registry stage verified 135 archive hashes with lifecycle scripts disabled, using 105,447,967 B of transfer and 246,552,294 B of staging. Installed settings and plugin hashes matched before and after the successful run. No live inference or GPU work ran. [DCP 3.2.2 release](https://github.com/Tarquinen/opencode-dynamic-context-pruning/releases/tag/v3.2.2)

Cleanup removed 578,541,723 B of disposable dependencies and caches. All four runtime ports were closed, and verification passed again from the retained evidence.
