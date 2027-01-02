# OpenCode terminal filtering replay

The Round 57 candidate passed 8 of 8 paired synthetic offline cases. The installed baseline passed 6 of 8. Both preserved the expected evidence, and the baseline exceeded the per-result cap in the two long, varied-output cases.

| Synthetic case | Request turns | Baseline bytes | Candidate bytes | Reduction |
| --- | ---: | ---: | ---: | ---: |
| Varied terminal output | 1 | 71,044 | 3,634 | 94.9% |
| Accumulated terminal output | 8 | 2,555,932 | 129,172 | 94.9% |

Short, explicit exact-output, code, file-read and diagnostic controls preserved byte-identical tool output. Repeated terminal output produced the same request size in both arms. The three long-output fixtures checked five planted evidence lines, both boundary lines and a 12,000-character per-result cap. Each pair replayed identical inputs.

The replay checkpoints each completed pair. It resumes with the first incomplete pair after checking the fingerprints of the hooks, fixtures and controller. Changed inputs require a separate run.

The table measures UTF-8 bytes in serialized outbound requests, summed across turns. Model token use, answer quality, live stability and native context compaction remain unmeasured.
