# Headroom 0.46.0 offline screen

**Headroom passed the byte and evidence gate for one timestamped stack trace.** It offered no advantage for the repetitive build, short controls, or JSON queries with a known projection. For full-fidelity JSON, it produced smaller typed tables than JSON minification at higher processing cost. There is no basis here for a general deployment.

## Results

Median UTF-8 bytes and milliseconds over three repeats. The logscan times below use its installed CLI entry point in the same Python process, excluding process startup. The separate CLI replay produced identical output.

| Fixture | Headroom bytes / ms | Strongest eligible baseline bytes / ms | Evidence |
| --- | ---: | ---: | --- |
| Repetitive build | 18,623 / 1.95 | logscan 202 / 5.45 | Both kept the error and warning. Installed hook kept both in 797 B / 0.51 ms |
| Timestamped late stack trace | 422 / 2.15 | logscan with one line of context 522 / 18.98 | Both kept all four required lines. Headroom saved 19.2% and retrieved the byte-exact original in 3/3 runs |
| Short log | 42 / 0.22 | Raw 42 / no transform | Both preserved the full result |
| Wide JSON, known query | 76,996 / 8.81 | Field projection 157 / 0.93 | Exact count and all outlier fields |
| Nested JSON, known query | 10,433 / 2.43 | Field projection 151 / 0.25 | Exact nested metadata, count, and error fields |
| Short JSON | 105 / 0.24 | JSON minification 70 / 0.007 | Both preserved the complete object |

- For **full-fidelity JSON**, Headroom was 58.4% smaller than minified JSON on the wide table and 71.8% smaller on the nested table. Minification took 1.66 ms and 0.49 ms respectively. Headroom encoded arrays as typed tables, including a table string inside the nested object. A separate fixture decoder reconstructed every row, number, Unicode string, and null across all repeats. This establishes fixture round-trip for the tested table types. A consumer that requires ordinary JSON arrays would need decoding support.
- Headroom passed all 18 fixture runs. The output envelopes carried the fixture's source exit codes separately. Headroom did not run the source commands. Three repeats on synthetic fixtures do not establish model accuracy, token savings, or end-to-end latency. Worst observed transform times were 50.0 ms for the stack trace and 515.9 ms for the wide table. Import alone took 136.4 ms.

## Runtime and cost

- Python 3.13.5 on Windows. Preflight reported 22.13 GiB free RAM, 39.78 GiB available commit, and 75.72 GiB free workspace disk. Staged **70 pinned wheels**. Verified each SHA-256, required hashes for the offline installation, and ran dependency validation successfully. Downloaded **204.43 MiB** including PyPI metadata. The staging and installation tree measured **563.15 MiB** after install, with a conservative unpack bound of **993.38 MiB**. Wheel staging through the final install writes took about 56 seconds. The scored run took about 2.2 seconds. [Official Windows wheel and publisher attestation](https://pypi.org/project/headroom-ai/0.46.0/#files)
- Scored runtime used the in-process compression API with Kompress disabled, local token estimation, `HEADROOM_OFFLINE=1`, and `HEADROOM_BEACON=off`. The sandbox denied direct external IPv4 and IPv6 probes. The Python audit guard also denied socket creation and subprocess launches. An initial unscored configuration tried to load a tokenizer and hit the guard. The scored configuration recorded **zero network or process-launch attempts reaching the guard**. No tokenizer download, model, proxy, or inference was used.
- Headroom peak working set was **59.53 MiB**, inclusive of its Python process. It built a **60 KiB** SQLite recall file inside the test sandbox. The pinned wheel manifest and lockfile are retained. The temporary installation and downloaded wheels were removed after verification.

## Evidence and decision

Keep the current default. The only tested workload that qualifies for further review is opt-in handling of timestamped stack traces. The typed JSON results are worth considering only for consumers that need complete arrays and can decode the table format. Leave known-field queries with the existing projection. No Qwen run or live configuration change was made.
