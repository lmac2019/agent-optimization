# Local workflow optimization results

In these small tests, compacting highly repetitive log reads reduced evaluated prompt tokens substantially. Project-relative file guidance helped with ambiguous names. Lower reasoning effort helped short separate repairs, while the tested routing changes slowed the longer joint comparison.

## Round 53 · Repetitive logs

Each candidate ran separately against Round 52 in isolated OpenCode sessions with paired prompts, restricted tools and automatic reasoning effort. The log intervention compressed at least 12 consecutive identical short lines into one example, an inclusive line range and a count. It applied to eligible numbered log reads on the outgoing request and bypassed explicit requests for raw output.

| Measure | Baseline | Candidate |
| --- | ---: | ---: |
| Checks passed, all log tests | 8/10 | 9/10 |
| Turn seconds, all log tests | 31.46 | 27.03 |
| Evaluated prompt tokens, all log tests | 30,077 | 26,141 |
| Evaluated prompt tokens, repetitive subset | 13,472 | 504 |
| Checks passed, repetitive subset | 6/6 | 6/6 |

The repetitive subset repeated one 560-line fixture in opposite order. Both arms found the requested facts and counted 556 heartbeat lines. The outgoing result fell from 33,939 to 470 characters. The nonrepetitive control contained incidental shell denials and a baseline indexing error, so its score difference cannot be attributed to compaction. No native context summary was triggered. Separate read-reuse guidance failed to sustain its initial advantage, with 13/14 checks versus 14/14 for baseline.

## Round 54 · Reasoning effort and recovery

Two three-turn sessions per arm tested repairs in separate contexts. Two five-turn sessions per joint arm tested both repairs in shared context. Tasks introduced deterministic faults into configuration and log utilities. A recovery required the same failing check to return success after the last edit in the repair turn. Independent checks graded the final source copies. Times exclude warm-up, loading and grading.

| Set | Arm | Turn seconds | Evaluated prompt tokens | Generated tokens |
| --- | --- | ---: | ---: | ---: |
| Separate | Installed | 65.65 | 23,215 | 3,319 |
| Separate | Lower effort | 52.76 | 26,957 | 1,983 |
| Separate | Recovery reminder | 68.50 | 25,328 | 3,469 |
| Separate | Both | 57.98 | 30,115 | 2,309 |
| Joint | Installed | 112.87 | 46,774 | 5,225 |
| Joint | Lower effort | 162.14 | 51,485 | 9,019 |
| Joint | Both | 171.16 | 52,112 | 8,545 |

All 20 repairs and 14 final test gates passed. The recovery reminder had no observed acceptance benefit. Lower effort generated fewer tokens in separate tasks but evaluated more prompt tokens and introduced tool errors. There was no recovery-only joint arm. Joint decode speed varied from 67.8 to 85.8 tokens per second. Timing differences reflect both inference throughput and different tool trajectories.

## Round 55 · Project discovery

Four synthetic projects each ran once per arm with identical prompts, fresh profiles, the same plugins and matched read and edit permissions. Two projects had duplicate basenames and two specified exact paths. Within each condition, one pair started with the baseline and the other started with the candidate. The candidate added both a relative path inventory and guidance about duplicate names. Effort was requested as automatic, with low observed on all 36 engine requests.

| Measure | Installed | Inventory and guidance |
| --- | ---: | ---: |
| Independently accepted and clean | 1/4 | 3/4 |
| Both targets read before editing | 2/4 | 4/4 |
| Successful read calls | 6 | 12 |
| Permission denials | 16 | 0 |
| Evaluated prompt tokens | 12,528 | 11,087 |
| Generated tokens | 2,189 | 1,429 |
| Turn seconds | 60.65 | 30.50 |

Both arms found the files in the explicit-path controls. In the ambiguous cases the baseline found both targets before editing in 0/2 jobs and the candidate in 2/2. The candidate still failed one repair because it trimmed the lookup input without normalizing case. The initial grader rejected valid multi-statement functions. The corrected grader rechecked all eight snapshots, preserved scope checks and changed two candidate jobs to passes without rerunning inference. The [per-job data](../benchmark/round55/round55.csv) preserves original and corrected clean grades.

Excluding the dispatch pair, which failed in both arms, the totals were 23.26 and 23.34 seconds, with 9,696 and 8,364 evaluated prompt tokens. The sample has one run per project and arm. Strict read permissions can amplify the cost of guessing a path. The experiment cannot distinguish the inventory's contribution from the guidance's contribution.

Evaluated prompt tokens count tokens processed by the engine after cache reuse. Generated tokens count engine output. A clean pass combines functional and scope acceptance with required tool behavior. The benchmark uses local inference counts and does not estimate hosted allowance savings.

