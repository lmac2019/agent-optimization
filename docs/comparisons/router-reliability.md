# OpenCode Local router reliability

A previous launcher reported an intentional stop for insufficient memory after three consecutive low-resource samples. The surviving console identified the guard but did not identify which resource crossed its floor. A later offline observation did not provide enough evidence to determine a cause.

The new router draft passed 10 independent host tests. A Windows loopback test verified that an isolated listener was recognized by its actual process ID and that a different process ID was rejected. The remaining tests used synthetic child failures, stop requests and resource samples. The verified router file was installed for the next normal launch. The live engine and desktop continued running. Model startup and recovery on the installed build remain unverified.

The router can retry a once-ready, owned Seppia child one time after an unexpected nonzero exit. Recovery checks the selected backend, resource headroom, port availability, authenticated model catalog and listener process ID. The same owner check applies before initial Seppia readiness. The retry does not reopen the desktop or replay interrupted work. Intentional stops, resource guards, startup failures and benchmark modes are excluded from retry.

The active guard keeps its original thresholds. It stops after three consecutive samples below 1.25 GiB free VRAM, 1.25 GiB free physical RAM or 3 GiB available commit, with an immediate stop below 3 GiB free disk space. After a resource stop, recover headroom and restart manually. The original higher launch floors remain in place.

Router diagnostics use a bounded local event file with one rotation. Fields include timestamps, process and launcher identifiers, event type, child exit status and numeric resource samples and thresholds where available. A separate offline-verified passive monitor can correlate a small allowlist of OpenCode errors with router events by time. The monitor records bounded metadata and does not retain prompts, responses, keys or raw error bodies. Timestamp proximity does not establish causation. The monitor was not enabled or run as a live service.
