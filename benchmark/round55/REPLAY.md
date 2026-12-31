# Round 55 replay and code review

Use Python 3.13 on Windows. Extract the archive to a writable folder. Model jobs require the same installed OpenCode Local profile, cached executable and weights. The evidence records the launcher, profile and plugin hashes. The bundled Round 54 timing fixture contains only numeric timing records.

| File | Entry point and responsibility |
| --- | --- |
| `controller.py` | Queue bounds, one configurable retry, deadlines, resource samples and Windows process-tree ownership |
| `local_run.py` | `python -B local_run.py --run new-run` runs the fixed eight-job matrix with isolated profiles and the installed launcher guards |
| `cases.py` | Project fixtures, bounded file inventory and independent functional and scope checks |
| `test_offline.py` | `python -B test_offline.py` checks fixture accounting, queue failures, resource guards, descendant cleanup and grading |
| `regrade.py` | `python -B regrade.py <copy-of-run-01>` reruns checks on archived source snapshots without inference |
| `summarize.py` | `python -B summarize.py run-01` folds per-attempt evidence. The packaged evidence is limited to local benchmark measurements |
| `run-01/` | Original and corrected scores, per-attempt metrics and saved production files |

Each arm starts in a fresh project and private profile. Both use the same copied installed plugins, model, automatic effort, exact source permissions and shell deny rule. The candidate adds a project-relative file inventory and selection guidance to the copied profile. The controller checks the installed profile hashes between jobs and verifies release of port 18764. Credentials stay in process memory or environment variables. The archive excludes session databases, credentials, assistant reasoning, and raw server output.

The runner is sequential and Windows-specific. The guard checks an unoccupied loopback port and relies on the installed launcher's exclusive bind. It has no cross-application reservation before bind. Only processes in the runner's own Windows jobs are stopped. The safe grader accepts a bounded set of pure Python statements for these fixtures. New fixture families may require new test cases and a reviewed source gate. The strict fixture permissions can magnify the cost of guessed paths. Live replay depends on the local installation and should use a new destination directory.
