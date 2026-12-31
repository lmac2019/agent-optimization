# OpenCode Desktop model check

Two live sessions used Build, Low effort, the same local llama.cpp router, one model resident at a time and a 65,536-token context limit. Both Qwen4 35B A3B AD-IQ4_XS models were selected in the desktop picker. The local effort menu offered Off, Low, High and XHigh.

| Model | File extraction | Exact follow-up | Last engine request |
|---|---|---|---:|
| Standard v2 | Pass | `500,2` ✓ | 1.646 s |
| Uncensored v6 | Pass | `472+28=500, 3-1=2` ✗ | 0.750 s |

Both computed the correct numbers. Only Standard met the exact output contract. Prefer Standard for structured output pending more trials. One pair cannot establish a speed or accuracy ranking. The timings cover the final server request only. They exclude loading, earlier requests and interface overhead. Cache state and prompt lengths differed.

An earlier Uncensored session lost its server after the first answer when the memory guard stopped it. The launcher was changed to trim the loaded worker's working set within the owned Windows job. The guard thresholds stayed in place. Both sessions above completed after the fix. Long-session stability remains untested.

## Reproduction

Use an isolated folder with this `result.txt` file.

```text
ticket=ORBIT-482
state=resolved
retries=3
duration_ms=472
```

1. Read only result.txt using the read tool. Return one JSON object with keys ticket, state, retries, duration_ms. Use integers for numeric values. No Markdown, explanation, shell commands or edits.
2. Using only that result, add 28 to duration_ms and subtract one from retries. Return exactly two integers in that order separated by a comma, with no spaces or other text. No tools.

Score the first reply by parsed JSON keys, values and types. Compare the second reply literally against `500,2`. This test exercised the desktop and did not isolate interface overhead against a CLI control.
