# Qwen replay of saved Headroom captures

**Keep the current defaults.** The nested Headroom capture cut fresh input by 49.8% and total attempt time by 22.7%, but scored 0/3 against minified JSON’s 2/3. Neither arm passed the stack trace or short JSON control. No Headroom workload passed the correctness gate.

## Matched results

Token columns show totals across three repeats. Every prompt token was freshly evaluated. All 18 attempts reported zero cached tokens. Wall time includes the replay worker, inference, grading, and capture.

| Task | Arm | Exact answers | Fresh input | Generated | Prefill / generation | Attempt sum / median |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Late stack trace | Contextual logscan | 0/3 | 1,113 | 430 | 19.513 / 5.368 s | 25.691 / 2.666 s |
| Late stack trace | Headroom | 0/3 | 993 | 407 | 2.547 / 4.596 s | 7.967 / 2.096 s |
| Nested JSON | Minified JSON | 2/3 | 39,036 | 278 | 17.014 / 3.279 s | 21.233 / 7.199 s |
| Nested JSON | Headroom | 0/3 | 19,596 | 429 | 10.478 / 5.088 s | 16.419 / 4.631 s |
| Short JSON control | Minified JSON | 0/3 | 327 | 448 | 1.192 / 5.125 s | 7.136 / 2.504 s |
| Short JSON control | Headroom | 0/3 | 408 | 689 | 1.276 / 7.864 s | 10.071 / 2.458 s |

The tokenizer counted the complete formatted requests at **371 vs 331** tokens for stack trace, **13,012 vs 6,532** for nested JSON, and **109 vs 136** for short JSON. Both wide JSON arms were skipped without generation. The full local capture was **54,499 tokens** and Headroom was **29,023**, so the local arm exceeded the **39,300-token** operating budget before the 1,024-token generation reserve. No content was cropped.

All 18 generation requests completed normally. Sixteen final answers failed strict JSON parsing. The two parseable answers both passed every exact field check and came from the minified nested JSON arm. The stored evidence contains verdicts and field flags. Final answer text and reasoning were discarded, so the syntax failures cannot be diagnosed further from these artifacts. The first stack baseline request carried most of that arm’s prefill cost. Its three-attempt sum is sensitive to startup order.

## Cost, scope, and release

- Total **61,473 input tokens**, all fresh, and **2,681 generated tokens**. Attempts took **88.517 s**. Token preflight took **0.254 s**, model startup **40.737 s**, and the full guarded run **132.659 s**.
- All requests asked for **low effort with thinking enabled**. The backend returned the expected model ID, and its usage reconciled against the preflight tokenizer. The response did not report applied reasoning effort, so actual effort remains unverified.
- Replay sent immutable saved payloads directly to the owned local Qwen endpoint. It measured representation and inference costs, without OpenCode tool routing, Headroom runtime, retrieval, or conversation compaction. Earlier median transform costs were **18.975 vs 2.148 ms** for logscan and Headroom on the stack, and **0.486 vs 2.428 ms** for minification and Headroom on nested JSON. Earlier Headroom import took **136.374 ms**.
- Free VRAM was **21.727 → 4.848 → 21.727 GiB** before, at the sampled minimum, and after cleanup. Free RAM was **22.190 → 6.974 → 22.419 GiB**. Available commit was **39.866 → 19.387 → 39.899 GiB**. The owned launcher exited **0**, a separate bind check confirmed port **18764** was free, and the installed launcher, settings, guidance, and plugin hashes matched the preflight.
- The run retained **36,702 B** in two JSON files under `work/qwen-live-01/`. The **17,882 B** temporary attempt tree was removed. No model answer text, reasoning, or credentials were retained.

Use the installed terminal filter for repetitive output, contextual logscan for this stack-trace workflow, native field selection for known JSON queries, and minified JSON when complete data is required. The full-fidelity Headroom option remains blocked on exact-response reliability. Wide JSON remains unmeasured in a fitted pair. No deployment or follow-up inference run was performed.
