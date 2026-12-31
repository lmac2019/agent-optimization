# Strata compatibility on Windows with an RTX 4090

**Keep llama.cpp for these two Qwen4 35B A3B builds.** [Strata v0.2.48](https://github.com/Niko1221/Strata/releases/tag/v0.2.48) with CUDA engine 0.1.100 could not run either original AtomicChat AD-IQ4_XS pair. This is a compatibility result. There is no paired speed, tool-use or quality score.

| Model | Strata | llama.cpp |
|---|---|---|
| Standard v2 | Both files parsed. CUDA validation rejected different compression types for expert gate and up tensors in layers 14–19, 21 and 30. The Qwen4 packer also disallows that layout. | Loaded twice. The first request hit a template error. Explicitly disabling thinking alongside effort Off produced the expected answer `42` in 0.654 s, with 3 generated tokens. |
| Uncensored v6 | Validation and direct indexing passed. Loading the original second file failed with exit 1 because the per-layer token embedding table uses unsupported Q4_1. | Previously passed [desktop extraction](desktop.md). No new timed run after the Strata failure. |

Standard readiness took 36.822 s initially and 16.660 s on retry with a warm file cache. Neither represents desktop response time. The benchmark ports were released. The two digest-verified software archives totaled 772,796,562 bytes. Cleanup removed 3,033,573,406 staged bytes including temporary files and the prepared index. These figures measure files, not physical writes.

For a future paired test, check both shards of [Unsloth UD-IQ4_XS](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/main/UD-IQ4_XS) against the [Strata Qwen4 requirements](https://github.com/Niko1221/Strata/blob/v0.2.48/docs/QWEN4_35B.md) before downloading roughly 32 GB. Use the same files on both engines. This would test a different model build. No new weights were downloaded.
