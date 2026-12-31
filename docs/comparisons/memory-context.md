# Offline follow-up for Context Mode and Claude-Mem

Keep targeted logscan and curated SQLite for the tested workloads. Context Mode 2.2.25 recovered freshness with an explicit source purge. Claude-Mem 18.4.0 booted and saved records locally. Its keyword search returned both revisions of the same fact.

## Context Mode 2.2.25

- One scripted OpenCode 2.6.7 turn completed with exit 0. It performed six successful tool calls and a denied-file control. The control was correctly blocked, and the model request trace contained no canary.
- The initial search returned the original diagnostic in 829 B. The source purge reported six rows removed in 65 B. The 188 B control search then reported zero hits across zero sources. Re-indexing returned an 87 B acknowledgment. The final 829 B search returned the updated diagnostic alone.
- Purge, re-index and search returned 981 B together. The control search added 188 B. The entire seven-call turn returned 2,174 B of tool text. The interval between mock requests around the purge was 31.934 ms, including host overhead. These byte counts exclude model input beyond the tool replies. The earlier logscan control returned the current line in 138 B across 3/3 runs at a 65.129 ms median CLI time. The two timing measures cover different work.
- The freshness result required the caller to know that the source changed and request the documented purge. This was one synthetic file and one run. Automatic freshness and repeatability remain unmeasured. [Context Mode 2.2.25 tools reference](https://raw.githubusercontent.com/mksglu/context-mode/v2.2.25/docs/tools.md)

## Claude-Mem 18.4.0

- The verified official worker ran with Bun 1.3.14 in an egress-blocked sandbox. The test used its bundled text routes, an isolated profile, manual saves, keyword search and an owned loopback port. Observer, semantic search, updates and telemetry were disabled. No lifecycle scripts or inference model ran. Both databases recorded zero observer model calls. [Claude-Mem 18.4.0 release](https://github.com/thedotmack/claude-mem/releases/tag/v18.4.0)
- Three manual saves returned HTTP 200 and wrote three observations. The first same-profile restart exited with Windows status `0xC0000008`. A fresh profile started from a SQLite backup of the seed database, passed its database integrity check, and exposed all three saved records. The worker’s shutdown endpoint returned HTTP 200 and logged completion. The process exit code was 1. All owned loopback ports were released.
- Structured search passed 3/5 checks in the recovery profile. It found the saved current value after recovery, returned zero observations for an unknown key, and isolated the second project. It returned both revisions for the shared key and the superseded revision for an explicit historical-key search. These two checks measure current-only lookup and superseded-value suppression against the curated baseline.
- Curated SQLite passed 6/6 in the existing comparison, including a source change check. The Claude-Mem route used direct saves with no linked source, so source freshness remains unmeasured for this route. Automatic capture, observer cost, and live OpenCode integration also remain unmeasured. The current result supports retaining the curated default for exact, versioned recall.

## Transfer and evidence

Claude-Mem cumulative package body transfer reached 316,892,846 B against the 536,870,912 B cap, including the prior partial stage, the root archive and Bun. The Context Mode re-stage transferred 1,749,227 B. Each newly staged archive matched its npm SHA-512 integrity. Cleanup removed 276,452,050 B of disposable archives, extracted runtimes and caches. The five measured folders retain 28,214,676 B, including the previously staged Claude-Mem root archive and synthetic run evidence.
