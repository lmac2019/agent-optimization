# Qwen JSON-constrained follow-up

**The short-control gate stopped the run.** Both arms returned valid JSON on all six attempts. Minified JSON passed all three exact typed answers, while Headroom passed two. In the failed Headroom answer, none of the four expected fields passed its exact check. This was a content failure in a valid object. No longer task ran.

| Short JSON arm | Valid objects | Exact answers | Fresh / cached / generated tokens | Total / median attempt time |
| --- | ---: | ---: | ---: | ---: |
| Minified JSON | 3/3 | 3/3 | 327 / 0 / 368 | 6.474 / 2.148 s |
| Headroom | 3/3 | 2/3 | 408 / 0 / 655 | 11.335 / 2.301 s |

- The same `json_object` constraint applied to both arms. Independent checks matched the six jobs to the frozen seeds, payloads, order, and strict answer keys. All token totals reconciled with the engine and tokenizer. The previous unconstrained control had six syntax failures. Those discarded answers cannot be regraded for content.
- Complete prompt sizes were **109 vs 136 tokens** for the short control, **371 vs 331** for the stack trace, and **13,012 vs 6,532** for nested JSON, in local/Headroom order. All three pairs fit. Stack and nested JSON stopped at the control gate before generation. Wide JSON was excluded by design.
- The run took **71.726 s**, including **50.353 s** of startup. Minimum sampled free VRAM and RAM were **4.946 / 7.063 GiB**, recovering to **21.808 / 24.087 GiB**. The owned launcher exited 0. A separate check verified that port 18764 was free and installed settings and original evidence hashes were unchanged.
- Low effort with thinking was requested in all six attempts. The backend did not report applied effort. The replay measured saved representations on the local backend with constrained decoding. No final answers or reasoning were retained.
