# OpenCode Local on your desktop

## Start a session

1. Press the Windows key, search for **OpenCode Local**, and open it once. Choose the entry without **CLI**. The terminal runs your private Qwen4 server. Leave it open. The launcher checks memory and disk space, then starts the desktop app while the model loads.
2. Wait for **READY** in that terminal before sending a prompt. The loading time updates about every 10 seconds. Startup can take a minute, with a four-minute timeout.
3. In the desktop app, open your project folder and start a new session. Check that the model is **Qwen4-35B-A3B-Uncensored-AD-IQ4_XS** under **localqwen**. For automatic effort, leave the variant at **Default** or unset. If a previous choice stuck, clear it.
4. Try “Scan this folder and list the top-level files. Do not change anything.” Review permission requests before allowing file edits or shell commands.
5. After the last answer finishes, switch to the server terminal and press **Q** to release GPU memory. Closing the desktop app alone can leave the server running. If OpenCode shows **OpenCode keeps running in the background**, choose **Quit** to close the window. You can review background behavior in Settings → General.

## If only a terminal appears

- **Loading** means wait. Use Alt+Tab to check for an existing OpenCode window. Avoid starting a second server.
- **READY** means the model is listening. If the desktop window is missing, launch **OpenCode** from Start, or open the desktop application while leaving the server running.
- **Low resources** means close other GPU-heavy programs, check free space, then try again. While Qwen loads, a separate check watches RAM and disk even if the graphics driver stalls. The server checks for 20 GiB free GPU memory, 16 GiB free physical RAM, 29 GiB available commit and 3 GiB free on both C and D before loading.
- **Address already in use** means another program has port 18764. Look for an existing server terminal. Do not stop unknown processes.
- **Timeout or model stopped** means read the terminal and latest startup log. The launcher replaces that log on the next load. Keep the local API key private.
- **OpenCode Local CLI** is the terminal interface. The regular OpenCode app and CLI need the local server to be running to use this model.

## Choose the reasoning effort

Default uses an automatic rule on the local Qwen4 build, plan and bounded-local agents. The UI may still show Default during a request.

| Task | Expected effort |
|---|---|
| Scan files, look up a value or do routine work | Low |
| Investigate, research, compare or review | High |
| Debug, diagnose or find a root cause | Xhigh |
| First recognized failing verification in a prompt | Xhigh for the next request, then normal routing |

The rule reads prompt wording and recognized shell results. It can miss ambiguous cases. It never reruns tests by itself. Choosing **off**, **low**, **high** or **xhigh** explicitly pins the setting. Medium is unsupported. For important work, check the answer against a real test or source.

## Context and disk use

OpenCode automatically summarizes long sessions. The current 40% buffer aims to compact near 39,300 tokens on this model. Background summaries are off, so a brief wait during compaction is normal. Put critical constraints and the current test command in a short project note for longer tasks. A summary can lose details. Compaction controls the text sent to Qwen and does not delete old chats.

OpenCode stores chats, tool results and other data locally. The first desktop launch created about 669 MiB of runtime and app files on C. The storage checker counts shared browser files once. Model files are in the configured model directory. The server runs one job at a time at http://127.0.0.1:18764/v1. Avoid concurrent GPU rendering. Use the packaged storage checker to compare with a locally saved baseline.


This reads metadata on demand. It does not run in the background. The database total is included in data. The work and outputs folders include benchmark files. This reports file sizes, which differ from total drive writes.

## Delegation

Use bounded tasks with a clear interface and independent acceptance checks. Give the agent only the relevant files and requirements. Log requested effort, output quality, elapsed time and retries. Verify the actual backend before attributing any improvement to a reasoning setting. CLI 2.6.7 passed isolated local inference and subagent routing tests. For small lookups, prefer direct filtered search. The separate 4B worker was tested only in isolation. See the tracker for results.


See the [optimization tracker](optimization-history.md) for measurements, proposed changes and the next experiment.

## Quick local answers

With the local server running, use `opencode run --agent quick-local "Your self-contained question"` for text already in the prompt. This optional primary agent pins local Qwen4 v6 and denies tools. Use the regular agent for files, research or commands. The profile lives in ~/.config/opencode/agents/quick-local.md.

## PowerShell and retry protection

Restart OpenCode for the local guard. Build and Plan keep their normal scope and stop repeating identical failures. For a short task, use `opencode run --agent bounded-local "Your task"` with Qwen4 running. This optional profile reserves its eighth step for a summary. Check partial changes before resuming any file operation.

Count and preview nonsecret files in a selected folder with PowerShell.

```powershell
Get-ChildItem -LiteralPath . -File -Filter '*.txt' -ErrorAction Stop |
    & ./tools/psbrief.ps1 -Property Name,Length
```

The sampler shows five first and two last entries by default. For Select-String results, use -Property Filename,LineNumber. Apply it at the end of a pipeline. Never feed its sample into a bulk operation. See the optimization tracker for limitations and rollback.

## Pin a CLI variant

With the local server ready, use `opencode run --model "localqwen/Qwen4-35B-A3B-Uncensored-AD-IQ4_XS#xhigh" "Your task"` to force xhigh. Omit the suffix to use automatic routing with the default variant. Restart OpenCode to load plugins and variant changes. Record requested and observed effort separately when testing.

## Shorter command output and reliable file reads

- For files in the current project, use explicit relative paths. Example request — “Read ./cmdbrief.py and ./logscan.py in this project only. Use the read tool. If either read fails, stop and name the missing file.”
- For known log patterns, ask for matching lines first. In PowerShell run `Select-String -LiteralPath .\checks.log -Pattern ERROR`. In CMD run `findstr /n /c:"ERROR" checks.log`. A findstr exit code of 1 means no matches. Neither command detects errors described with different wording.
- For a noisy, trusted, noninteractive test in PowerShell, run `python ./tools/cmdbrief.py --signals-only -- python -m unittest`. Omit `--signals-only` when you need surrounding lines. The helper preserves the command exit code. It limits displayed lines and can miss evidence.
- For file operations, select with -LiteralPath and -Filter, verify the total and check the destination afterward. Apply samples only to output. Keep full records for actions and verification.

## Automatic terminal sampling

Restart OpenCode once to load the filter. For normal local Build, Plan and bounded-local sessions, no instruction is needed. On long repetitive shell logs, the model sees a labeled sample. The original OpenCode tool result remains available up to OpenCode’s own limits. File reads, ordinary listings and small outputs stay unchanged.

To bypass sampling, include **full terminal output** or **raw** in your request. For example, “Review the full terminal output from the previous command without rerunning it.” This works while the original result is still in context. It cannot restore data removed by compaction, native truncation or cmdbrief.py. For exact analysis, filter the source log directly. Never rerun a command with side effects just to recover output.

## Optional technical recall

[Shared lookup guide](technical-recall.md) covers technical facts, source checks and linked decisions. Use only when needed.

## Image recognition

Open **OpenCode Local** and wait for **READY - Qwen4 with vision is available in OpenCode**. Use the local Qwen4 model in a fresh chat. Attach a PNG or JPEG to the message and confirm you see an attachment before sending. A path typed as text alone does not supply pixels.

For screenshots, try “Transcribe the highlighted error exactly and identify the failed row. Mark uncertain characters.” For small text, crop to the relevant region first. Verify ambiguous characters, especially a slashed zero. Use original text for critical values when possible.

If you started the server before the vision update, finish the task, press Q in that server terminal, quit OpenCode and launch OpenCode Local again. Check last-start.log for loaded multimodal model if recognition fails. The launcher checks the local projector and confirms vision is active before announcing readiness.

## Round 51 · Reusing long reports

Quit and reopen OpenCode Local once after the update. In Build with local Qwen4, keep follow-up questions in the same chat. Paste a report once, then ask about its results without pasting it again. If a file changes, say “Read notes.txt again now.” No cache command is needed. For important tests, check the actual tool result and exit code. A denied command never ran.

## Round 53 · Repeated log lines and memory

After restarting OpenCode, Build with local Qwen4 automatically shortens long runs of identical lines from large .log reads. The displayed range includes the example line in its count. To inspect everything, ask “Read build.log again with raw lines.” The source file stays intact. The normal context buffer remains 40%.

See the [technical recall guide](technical-recall.md) for the historical lookup workflow.

