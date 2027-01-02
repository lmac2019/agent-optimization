# OpenCode Local GPU headroom

The passive diagnostic watcher records dedicated VRAM, physical RAM and available commit, using the same GPU index as the launcher. It samples about every 15 seconds using a bounded NVML worker and rotates the compact numeric resource history. Launch shortfalls apply to starting a model. A loaded model can be well below the launch floor while it still has sufficient running headroom.

| Free resource | Loading floor | Running floor |
| --- | ---: | ---: |
| Dedicated VRAM | 20 GiB | 1.25 GiB |
| Physical RAM | 16 GiB | 1.25 GiB |
| Available commit | 29 GiB | 3 GiB |

A manual check compares free resources with both floors and only offers Windows per-app dedicated-memory estimates when adapter identity and the counters are consistent. Windows may account for cross-process shared GPU memory in each process. The measured host produced inconsistent process estimates, so the check reported attribution unavailable. The watcher stores numeric resource history without process names, messages, or command lines. It takes no process actions and does not change the resource guards. [Windows GPU memory accounting](https://devblogs.microsoft.com/directx/gpus-in-the-task-manager/)

## One local model load

One short Uncensored v6 Low request on the installed Seppia configuration was observed on an RTX 4090 with 24,564 MiB total dedicated memory.

| Checkpoint | Free dedicated VRAM |
| --- | ---: |
| Before starting the server | 22,083 MiB |
| Server ready with model unloaded | 22,037 MiB |
| After the request and model load settled | 2,098 MiB |
| 65 seconds later | 2,146 MiB |

Free system RAM fell from 22.707 to 5.742 GiB and available commit fell from 38.059 to 12.831 GiB from baseline to the loaded observation. These are system-wide snapshots from one run. They do not measure allocation by process, maximum pressure, or headroom under concurrent video enhancement or other GPU workloads.

## Verification

Eight offline tests covered classification, stale and missing values, inconsistent process counters, timeout handling and history rotation. A read-only host check reported 2.12 GiB free of 23.99 GiB, in agreement with an independent 2,171/24,564 MiB NVIDIA query. That sample was below the launch floor and above the running floor. The passive watcher update did not change the engine or profile.
