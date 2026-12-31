# Offline integration screen for OpenCode context tools

**Initial screening only.** [DCP follow-up](dcp.md) and [memory and retrieval follow-up](memory-context.md) supersede the initial blockers below. DCP and Context Mode loaded and performed documented operations on Windows OpenCode 2.6.7. Neither cleared the full offline gate. Claude-Mem staging stopped within the download budget. No model was loaded.

| Candidate | Pinned release | Verified result | Live gate |
| --- | --- | --- | --- |
| DCP | 3.2.2, AGPL-3.0-or-later | Two isolated mock turns completed the native compression tool. The compressed follow-up request contained the synthetic summary marker. The repeated-shell stress fixture completed 0/2 turns on each arm. | Blocked. No complete matched multi-turn comparison. |
| Context Mode | 2.2.25, Elastic License 2.0 | Native indexing and search retrieved the exact diagnostic. Both denied-file probes were blocked without exposing the synthetic canary. Re-indexing the changed file under the same source returned both old and new diagnostics. | Blocked on stale retrieval. |
| Claude-Mem | 18.4.0, Apache-2.0 core | The staging cap prevented acquisition of the primary tarball after dependency downloads. The independent curated SQLite baseline passed 6/6. | Blocked before package startup. |

## Results and limits

- **DCP.** The installed terminal filter and raw bypass still worked with the plugin loaded. In the two assisted mock turns, the earlier tool messages measured 690 B and 21,016 B. After a scripted compression call, the follow-up tool-message text measured 65 B in each turn, and the synthetic summary marker appeared elsewhere in the request. These are tool-message bytes, without the complete request, summary, and tool schema overhead. The mock supplied the summary. This establishes that the replacement mechanism ran and leaves model summarization quality, native compaction interactions, and cache savings unmeasured. [DCP release](https://github.com/Tarquinen/opencode-dynamic-context-pruning/releases/tag/v3.2.2)
- **Context Mode.** The first exact search returned 2,580 B. A narrower query in the refresh fixture returned 829 B before the edit and 1,641 B after re-indexing. After the edit, the installed logscan returned only the current diagnostic in 138 B across three runs, at a 65.129 ms median CLI time. The Context Mode byte counts exclude index acknowledgments. No matched end-to-end latency comparison was made. [Context Mode release](https://github.com/mksglu/context-mode/releases/tag/v2.2.25)
- **Claude-Mem.** Staging used 260,468,755 B of the 262,144,000 B transfer cap. The pinned root tarball is 17,058,912 B, with 1,675,245 B remaining. No Claude-Mem code ran. The curated SQLite baseline passed current fact, superseded fact, unknown key, cross-scope isolation, fresh-process recall, and changed-source checks. Its synthetic database was 32,768 B. This baseline does not establish Claude-Mem recall quality or observer cost. [Claude-Mem release](https://github.com/thedotmack/claude-mem/releases/tag/v18.4.0)

## Run conditions

The test host was Windows x64 with OpenCode 2.6.7 and Node 25.2.1. npm staging verified published tarball integrity and disabled lifecycle scripts. Transfer and final staging bytes were 105,447,967 / 246,552,367 for DCP, 4,525,611 / 11,296,304 for Context Mode, and 260,468,755 / 200,663,945 for the partial Claude-Mem stage. The mock phase used workspace-only synthetic fixtures, disposable profiles, a restricted shell and tool allowlist, and the local sandbox’s egress restrictions. Live settings matched their preflight hashes. Disposable dependency trees and mock caches were removed after verification.

The owned hosts exited and the loopback port was free. Cleanup removed 688,281,775 B of dependency trees and mock caches. The nine cleaned directories retained 9,708,001 B of checkpoint, fixture, and diagnostic data.
