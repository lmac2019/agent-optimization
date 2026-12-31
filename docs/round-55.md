# Round 55 · Project-aware OpenCode file discovery

**Recommendation. Keep Round 53 installed.** The candidate improved source discovery and passed 3/4 jobs, compared with 1/4 for the installed arm. Repeat with larger repositories and realistic discovery permissions before considering deployment.

| Metric | Installed | Candidate |
| --- | ---: | ---: |
| Independently accepted and clean | 1/4 | 3/4 |
| Both production files read before edits | 2/4 | 4/4 |
| Successful read calls, including project documentation | 6 | 12 |
| Tool errors, all permission denials | 16 | 0 |
| Turns with literal tool markup | 1 | 0 |
| Shell calls | 0 | 0 |
| Model turn time, seconds | 60.65 | 30.50 |
| Local inference requests | 20 | 16 |
| Engine prompt tokens evaluated | 12,528 | 11,087 |
| Engine output tokens generated | 2,189 | 1,429 |
| Isolated profile growth before cleanup, bytes | 6,043,048 | 5,297,312 |

## Design and findings

- Four identical-prompt pairs used fresh fixture copies, one local Qwen4 model and counterbalanced order within each condition. Two projects had duplicate basenames and two gave exact paths. The candidate added a generated project-relative inventory and guidance for resolving duplicate names. Both arms inherited the installed plugins and identical fixture permissions. Effort was requested as automatic. The request observer recorded low on all 36 local requests, and output counts reconciled with engine timings.
- On ambiguous paths, discovery passed 0/2 installed and 2/2 candidate. Acceptance passed 0/2 and 1/2. The candidate dispatch lookup trimmed its input but missed case normalization. On explicit paths, both arms found the files in 2/2 jobs. Acceptance passed 1/2 and 2/2. The installed alert lookup incorrectly matched legacy keys instead of normalizing the query alone.
- The first gate rejected valid multi-statement solutions. The corrected gate reran all eight saved snapshots, preserved the original grades and added checks for stored-key precedence. Two candidate jobs changed to pass. No model reruns. Small synthetic fixtures, one sample per task and arm, and tightly scoped reads limit generalization. One 37.39-second installed job accounts for the aggregate timing advantage. With that matched pair excluded, sums are 23.26 and 23.34 seconds.
- Round 54 used separate and multi-turn repairs. Its installed joint arm took 112.87 seconds over ten measured turns, evaluated 46,774 prompt tokens and generated 5,225. The combined experimental joint arm took 171.16 seconds, evaluated 52,112 and generated 8,545. Workload and intervention differ.

## Operations and hosted usage

- All eight jobs completed on the first attempt. The live phase took 155 seconds including startup and cleanup. Preflight free GPU/RAM/commit were 21.012/21.511/36.366 GiB. C and D had 77.218/303.695 GiB free, and port 18764 was available. The owned launcher exited 0. Port 18764 was free after the run, GPU/RAM/commit returned to 21.000/21.450/36.270 GiB, and the temporary profile tree was removed. Installed config, profile guidance, plugins and launcher hashes matched. No deployment or downloads.
- The temporary run tree was 11,641,460 bytes before cleanup, including both arms and temporary engine data. Drive-level free space moved by −0.155 GiB on C and stayed flat on D at the reported precision. Drive-wide changes include concurrent activity.
- Workflow `cmdbrief.py --signals-only` verified the offline suites using the actual exit codes. Seven checks passed before inference. Eight passed after correcting the gate, including from the packaged fixtures. The suite reconciles the original Round 54 CSVs and extracted numeric timing pairs. Independent grading ran as a separate bounded Python process. Both Qwen arms used identical installed terminal tooling.

## Code review and evidence

- `controller.py` owns the bounded queue, deadline, resource gates and Windows process trees. `local_run.py` is the live entry point. It creates isolated profiles and uses the installed guarded launcher.
- `cases.py` provides fixtures, the inventory and the independent grade. `test_offline.py` tests normal and failure paths. `regrade.py` reruns archived-source checks. `summarize.py` folds per-job evidence and optional hosted counters.
- `Round55-evidence.zip` contains the code, replay guide, sanitized evidence, original and corrected results, eight source snapshots and Round 54 test fixtures. The runner is sequential and Windows-specific. It checks exclusive bind but has no cross-application reservation before launch. The custom source gate covers the fixture family. The live CLI version string was unavailable; Windows file metadata reports 1.4.4.
