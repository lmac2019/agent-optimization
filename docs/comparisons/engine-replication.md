# Standard v2 on Windows • Six matched starts per engine

**Keep llama.cpp as the daily backend for now.** Seppia processed a new 32K lookup in a median 3.27 seconds versus 15.65 for llama.cpp. Across the six full sessions per engine, Seppia took 21.5 seconds longer. Longer sessions with frequent new prompts could change that result.

| Measure | llama.cpp | Seppia 0.8.7 |
| --- | ---: | ---: |
| Complete sessions, total seconds | 434.09 | 455.57 |
| Server readiness, total seconds | 206.68 | 320.33 |
| Streaming requests, total seconds | 194.31 | 109.92 |
| Readiness plus first visible token, median seconds | 51.13 | 63.95 |
| First request above 15 s to first token | 2/6 | 3/6 |
| Exact responses | 40/48 | 40/48 |
| Synthetic tool exchanges passed | 6/6 | 6/6 |
| Minimum free GPU memory, GiB | 5.01 | 1.87 |
| Minimum free physical memory, GiB | 1.56 | 6.26 |
| Minimum available commit, GiB | 17.02 | 10.52 |

Session time includes launch, requests, tool exchange, worker overhead and cleanup. Readiness means the server listed the expected model. Adding the first request's time to first visible token excludes client setup between the two measurements. Memory figures are system-wide minima at potentially different times. Commit is memory the operating system can still promise to applications.

## Did the engines compete for resources?

No. The controller ran a single blocking queue on one loopback port. It verified process exit and port release before continuing. All 12 servers exited with code 0. Each engine went first in three of the six pairs. The [session rows](../../evidence/engine-sessions-v2.csv) are in launch order and include starting resources.

| Free memory before launch, GiB | llama.cpp mean | Seppia mean | Largest gap within a pair |
| --- | ---: | ---: | ---: |
| GPU | 21.70 | 21.76 | 0.220 |
| Physical RAM | 24.61 | 24.63 | 0.162 |
| Commit | 38.87 | 38.91 | 0.189 |

The starting memory levels were similar. The engines chose different memory placement, which helps explain why their remaining headroom differed under load. The screen did not control OS file residency, background load, clock speeds or temperature. With alternating pair order, some starts immediately followed the same engine. Two llama.cpp starts took about 7 seconds to become ready, while the others took 47–49 seconds. The data cannot attribute that variation to a specific cause.

Treat total session time as descriptive. Subtracting server readiness leaves 227.41 seconds on llama.cpp and 135.24 on Seppia across the six sessions, including first-request delays and cleanup. Seppia won all six new 32K lookups, while llama.cpp was faster on five of six immediate 32K repeats. Only one 16K pair met the exact format on both engines, which limits comparison of time to a usable 16K answer.

## Median request duration in seconds

Each cell covers six responses, including formatting misses. New means the first submission of a prompt in that process. Repeat means an immediate byte-identical resubmission. Both servers reported extensive input cache reuse on repeats.

| Prompt | llama.cpp new | Seppia new | llama.cpp repeat | Seppia repeat | Exact, llama.cpp / Seppia |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short code list | 1.615 | 0.774 | 0.945 | 0.583 | 12/12 and 12/12 |
| 5K lookup | 2.979 | 0.681 | 0.168 | 0.117 | 10/12 and 12/12 |
| 16K lookup | 7.965 | 1.698 | 0.180 | 0.194 | 6/12 and 4/12 |
| 32K lookup | 15.649 | 3.270 | 0.173 | 0.190 | 12/12 and 12/12 |

All 96 streams completed in the planned length bands. Every lookup miss contained the requested code. The llama.cpp responses added Markdown bold markers six times and a closing thinking tag twice. Seppia added bold markers eight times. Each failure repeated on immediate resubmission. The exact-output scores stand because callers parsing a bare code can reject those additions. The two long first requests on llama.cpp both involved 32K prompts. Seppia exceeded 15 seconds on first requests at short, 5K and 16K lengths. These observations do not isolate a cause.

## How to repeat the comparison

- Use the same original Qwen4 35B A3B Standard v2 AD-IQ4_XS shard pair on an RTX 4090 with one slot, 65,536 context, thinking disabled, vision disabled and no drafter. The two engines use different native memory placement.
- Use llama.cpp with 13 CPU expert layers, lazy mode, flash attention, Q8_0 key and value caches and a 512 microbatch. Use [Seppia 0.8.7](https://github.com/sfumato-ai/seppia/releases/tag/v0.8.7) with native dense mode, INT8 cache, 2 GiB reserve, memory-mapped lookup table, qcache and host KV budget off.
- Follow [the payload generator](../../benchmark/engines/requests_v2.py). Its `workload()` supplies process order and payload hashes. Call `stream_payload(pair, size)` for the request and expected answer. Run each pair on both engines, alternating the leading engine. Start a fresh process each time and leave the OS file cache intact. The first prompt rotates across lengths. Each short response must reproduce the ordered comma-separated codes with optional whitespace around separators. Each lookup must return only the exact code.
- After eight streams, require a single structured `inventory_code` call for part `BX-17`, supply a fixed code `ZEBRA-702` locally and require that exact reply. No external tool runs.

These synthetic lookups have one distinct target among filler records. Six paired starts provide limited evidence about rare stalls. Startup varied with run order and the OS cache. An isolated OpenCode coding comparison remains necessary before any switch.

[Session evidence](../../evidence/engine-sessions-v2.csv) · [Request evidence](../../evidence/engine-requests-v2.csv) · [Earlier screen](windows-engines.md)
