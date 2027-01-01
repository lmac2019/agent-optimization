# Project discovery replication • 72 OpenCode attempts

**Keep the installed instructions.** [Round 56](round-56.md) found a 16.8% time saving on six tasks. On 12 new synthetic projects the same extra guidance produced two fewer clean completions and took 23.6% longer overall. This is a new comparison within the current environment. The launcher, configuration and four plugins changed between studies.

| All scheduled attempts | Installed | Added guidance |
| --- | ---: | ---: |
| Clean completions | 32/36 | 30/36 |
| Accepted code snapshots | 32/36 | 31/36 |
| Timeouts | 0 | 2 |
| Attempt seconds including failures | 705.255 | 871.344 |
| Total seconds per clean completion | 22.04 | 29.04 |
| Median attempt seconds | 18.05 | 20.81 |
| Observed inference requests | 193 | 281 |
| Ambiguous filenames, clean | 16/18 | 17/18 |
| Exact paths, clean | 16/18 | 13/18 |

Time per clean completion divides total attempt time by clean finishes. Attempt time includes failed attempts, per-job setup, the OpenCode turn and grading. It excludes shared model startup and segment cleanup. Across the three repeats the installed arm passed 10, 11 and 11 tasks. The candidate passed 10, 8 and 12. Both passed in 28 matched pairs, only installed in four, only the candidate in two, and neither in two. The candidate had a lower cumulative time on four of 12 tasks. Repeats share fixtures and should not be counted as independent projects.

## What the timeouts changed

Both timeouts occurred under the candidate. Slot 15 recorded one request with no edits. Slot 37 recorded 81 requests and the saved edits passed all 10 checks. Neither produced a completed CLI turn within 92 seconds. The cause is unknown. Each stop closed the server and released its port before resumption at the next scheduled slot. Segments cover slots 1–15, 16–37 and 38–72. No timed-out job was rerun. The two interrupted turns lack reconciled token and read counts. Blank CSV fields mean unknown.

| Excluding both affected pairs | Installed | Added guidance |
| --- | ---: | ---: |
| Clean completions | 30/34 | 30/34 |
| Attempt seconds | 653.894 | 684.839 |
| File reads | 172 | 209 |
| Evaluated input tokens | 193,405 | 220,031 |
| CLI cached input tokens | 777,417 | 1,026,932 |
| Generated tokens | 35,998 | 36,924 |

Guidance took 4.7% longer in this sensitivity check. Restricting to the 28 pairs with two clean finishes gave 520.905 seconds installed and 559.708 with guidance. These subsets are diagnostic. The all-attempt result remains primary.

## Scoring limits

Replaying 144 saved files reproduced all 72 original grades. A clean grade requires accepted edits within scope, both production files read before editing, successful CLI completion, a final response, and no shell calls, tool errors, malformed events or literal tool markup. The restricted Python grader accepts only a limited set of syntax and built-ins in one function per module.

- Static review found five submissions consistent with the supplied test vectors despite syntax restrictions. Slots 11, 12 and 51 used helpers, slot 34 added docstrings and slot 42 used `isinstance`. Slot 12 also treats a null value as missing, an untested edge case. Slot 42 assumes integer rings and would reject 5.0. A rejected module can record zero passing checks without any behavioral test running.
- Slots 14, 35 and 36 failed the botanical fixture. The hidden contract expects `quarantined`. The prompt does not name the field, so these misses partly reflect an ambiguous task.
- The official scores retain all failures. Small differences in clean pass counts are insufficient to conclude that the candidate makes coding less accurate.

## Reproduction

Use [the synthetic fixtures](../benchmark/discovery/fixtures.py) and [the slot-level CSV](../evidence/discovery-replication.csv). For each row, select `CASES[case]`, check `fixture_digest(case)`, materialize only `fixtures(case)` in a fresh directory and submit `prompt(case)`. Keep reference edits and tests outside the agent workspace. Each project has 74 files. The 12 tasks have 114 behavioral checks in total.

Use isolated OpenCode Build profiles and the same llama.cpp server with Qwen4 35B A3B Uncensored v6 AD-IQ4_XS. Pin Low for both arms. Allow read-only discovery and edits to the two production files. Disable shell access. Add only the fixture module's `GUIDANCE` string to the candidate instructions. Alternate which arm leads across matched pairs, with equal first-position counts in each path class per repeat. Preserve the published execution order.

All 474 observed requests carried Low and thinking enabled. The 70 uninterrupted turns reconciled 392 requests with engine and CLI evidence. The timeout records do not establish complete backend accounting. This test estimates local workflow cost with fixed requested effort and does not measure hosted usage or compare reasoning levels.

Before another rollout test, make field names explicit, separate syntax restrictions from functional failures, and add a bounded check for repeated requests after edits.
