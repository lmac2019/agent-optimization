# Windows CUDA inference engine screen

Seppia 0.8.7 ran both original AtomicChat shard pairs on RTX 4090. It matched the installed llama.cpp on every scored output and tool round-trip. Seppia took about one-fifth as long on the two Standard v2 long prompts. It used more VRAM and showed two first-token stalls above 15 seconds across separate starts. The sample supports further testing alongside the installed engine.

| Candidate | Result |
| --- | --- |
| Seppia 0.8.7 CUDA 13.4 | Loaded and generated from the original Standard v2 and Uncensored v6 pairs. It memory-mapped each model's original lookup table. |
| KoboldCpp 1.127.1 CUDA | The digest-verified Windows executable twice reported permission denied while extracting `VCRUNTIME140.dll`, including in a fresh temporary directory. The application stopped before its model loader. This leaves model compatibility unverified. |
| ik_llama.cpp | The official releases API listed the `t0002` prerelease with zero binary assets. The project documents `qwen4exp` in source. No official portable Windows CUDA release was available to test. |

[Seppia release](https://github.com/sfumato-ai/seppia/releases/tag/v0.8.7) · [Seppia CLI](https://github.com/sfumato-ai/seppia/blob/v0.8.7/docs/CLI.md) · [KoboldCpp release](https://github.com/LostRuins/koboldcpp/releases/tag/v1.127.1) · [ik_llama.cpp releases](https://github.com/ikawrakow/ik_llama.cpp/releases) · [ik_llama.cpp architecture support](https://github.com/ikawrakow/ik_llama.cpp/blob/main/README.md)

## How to read the timings

These were local OpenAI-compatible API requests with thinking disabled, temperature 0 and seed 91. No OpenCode UI, image, or live coding task was involved. The short tasks required 20 inventory codes in order, ignoring spaces around commas. The long tests each requested one code in 170 synthetic records. The final short request had its own prompt.

The short suite includes the first probe, three code lists and one two-request tool exchange. Summing their measured durations, excluding server startup, gives **19.58 s vs 6.23 s** for Standard and **20.56 s vs 15.40 s** for Uncensored (Seppia vs llama.cpp, approximate). Early stalls outweighed the lower median. Keep the current default pending repeated desktop sessions. [Individual measurements](../../evidence/windows-engines.csv)

## Standard v2 pair

Both servers read the same weights from local storage, served one sequence at 65,536 context on loopback, used 8-bit KV caches, and ran without vision or speculative drafting. Installed llama.cpp 1.1.0-dev build 12969, commit `74e7f4465`, used Q8_0 KV, 13 CPU expert layers and a 512 prompt microbatch. Seppia used INT8 KV, its automatic expert placement, native dense mode and a 2 GiB VRAM reserve. The engines apply different formats and placement to the same source weights. User configuration was left untouched.

### Short outputs and tools

| Metric | Seppia | Installed llama.cpp |
| --- | ---: | ---: |
| Correct 80-token code lists | 3/3 | 3/3 |
| End-to-end request time, seconds | 17.700, 0.631, 0.626 | 1.551, 1.215, 1.220 |
| Median request time, seconds | 0.631 | 1.220 |
| First visible token time, seconds | 15.595, 0.162, 0.171 | 0.632, 0.325, 0.318 |
| Structured tool call and exact reply | Pass, 0.506 s | Pass, 1.462 s |
| Server readiness in this session | 20.791 s | 49.261 s |
| Minimum free VRAM / RAM / commit | 2.06 / 6.95 / 13.36 GiB | 5.40 / 3.88 / 21.11 GiB |

The tool exercise checked the function name and JSON arguments in `tool_calls`, returned a fixed inventory record locally, and checked the final assistant text. It ran no external tool. The first timed request followed a successful 39-input-token gate. Most of Seppia's 17.7-second outlier occurred before its first visible token.

### Fresh-session long prompts

The run order was reversed. Two different synthetic records retrieved different exact codes. Seppia reported zero cached input tokens. Llama.cpp reported 13 cached template tokens per request.

| Input tokens | Seppia first token / total | Llama.cpp first token / total | Exact output |
| ---: | ---: | ---: | --- |
| 5,271 | 0.672 / 0.740 s | 3.394 / 3.530 s | Both passed |
| 5,282 | 0.637 / 0.691 s | 3.547 / 3.662 s | Both passed |
| 42, independent short request | 0.079 / 0.122 s | 0.224 / 0.319 s | Both passed |

Llama.cpp took 4.8× and 5.3× as long on the two long prompts. Both Seppia first-token times stayed below 0.7 s in this follow-up. Readiness reversed to 46.934 s for Seppia and 7.684 s for llama.cpp. The OS file cache was left intact, so these startup observations cannot establish a cold-load advantage. Minimum headroom across this follow-up was 1.95 / 5.96 / 12.83 GiB for Seppia and 5.39 / 3.50 / 21.07 GiB for llama.cpp. These are whole-system minima and occurred at different instants.

## Uncensored v6 pair

Seppia used the original 11.92 GiB Q4_1 lookup-table shard with `mmap`. Both engines scored 3/3 on the matched 80-token requests and completed the structured tool exchange.

| Metric | Seppia | Installed llama.cpp |
| --- | ---: | ---: |
| Server readiness | 53.620 s | 48.150 s |
| First visible token on the 39-token gate | 17.422 s | 1.872 s |
| End-to-end request time, seconds | 1.486, 0.476, 0.467 | 4.345, 1.517, 1.332 |
| Median request time | 0.476 s | 1.517 s |
| Structured tool call and exact reply | Pass, 0.409 s | Pass, 6.245 s |
| Minimum free VRAM / RAM / commit | 2.22 / 3.99 / 11.10 GiB | 4.71 / 1.85 / 15.64 GiB |

The extra Seppia delay appeared on the first gate in this run and on the first 80-token request in the original Standard run. These observations establish intermittent early-request latency. The underlying cause remains unverified.

## Storage and release

- Verified both official Windows binaries against the published SHA-256 digests. The downloads totaled 1,542,130,137 bytes and Seppia's extracted files totaled 1,326,051,728 bytes. No model files were downloaded or copied.
- Removed 2,868,246,870 bytes of temporary staging after preserving compact results, guard measurements, package digests and targeted diagnostic lines. All six live model processes exited 0, with no guard trips. The KoboldCpp bootstrap attempt exited before serving. Port 18837 was released in all seven recorded attempts.
- Free VRAM, physical RAM and commit headroom were 20.79, 20.76 and 35.39 GiB immediately after cleanup. These are system-wide snapshots. Staging totals measure files present, while physical drive writes were not measured.
