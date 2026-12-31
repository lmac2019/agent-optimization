# OpenCode offline verification

From the repository root on Windows, with Python 3.13 and Node.js, run the adapter-specific checks.

~~~powershell
python -B benchmark/round55/test_cases.py
python -B benchmark/round55/test_offline.py
python -B benchmark/historical/test_flatcfg.py
python -B benchmark/vision50/tests.py
node benchmark/historical/check45.mjs
node benchmark/historical/route_unit.mjs
~~~

The Round 55 controller test uses an ephemeral loopback port and short-lived child processes. The launcher test uses mocked resource samples and synthetic placeholders. For independent grading, copy the Round 55 `run-01` directory to a disposable location and pass that copy to `benchmark/round55/regrade.py`. See the [replay guide](../benchmark/round55/REPLAY.md).

Earlier experiment harnesses are archival source. Some depend on the original fixture layout or an installed local engine. The Windows launcher takes its model directory from `OPENCODE_MODEL_DIR` and expects local executables, model files and a locally supplied credential. Live replay has not been verified for this export.
