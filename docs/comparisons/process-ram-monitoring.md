# Per-process RAM monitoring

A passive Windows watcher can report private commit and resident private RAM separately. Private commit accounts for memory committed exclusively to a process, including pages that may not be in physical RAM. Resident private RAM is the private working set. Neither measure is interchangeable with system free RAM or available commit.

The watcher targets one Process V2 collection per second and records system free RAM and available commit alongside the separate top process rankings. It groups matching executable basenames and reports recent growth in private commit only when the process identity matches across snapshots. It tracks the owned engine and observed descendants when router and process identity evidence is available. Unverified lineage is marked separately.

The in-memory ring holds up to 64 samples. For an observed router guard or engine exit, the local journal retains up to 45 seconds before and roughly 10 seconds after the event, subject to sampling and rotation. The router event can be retained when the process-counter reader stalls. The gap to the last available sample is recorded so readers can distinguish stale evidence from simultaneous observations. A timestamp match does not establish the cause of memory pressure.

Eight independent offline tests covered identity matching, grouped totals, missing data, guard and exit retention, and rotation. A read-only host check finished in 0.556 seconds. Two native collections returned 252 unique rows each in 21 ms and 5 ms. These are two observed collection times and do not establish worst-case overhead or real-time coverage. No live guard, engine exit, or model request was induced.

The watcher records local executable basenames, process identifiers, times and memory values. It does not collect command lines, messages or file paths. The published evidence contains aggregate validation only. The update changes no engine, profile or resource threshold.
