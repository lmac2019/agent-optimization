# Technical recall experiment

The archived tool looks up reviewed technical records by exact key or keyword. Text search uses SQLite FTS5 and BM25 ranking. Linked lookups follow manually recorded relationships. Each result checks its cited source line and, when configured, the relevant dependency fingerprint. Parsed catalog and term caching last for one process.

The historical index and catalog are excluded. To try the implementation, provide a reviewed local catalog and source documents matching the schema in `tools/recall.py` and build its index. Consult the original technical source for current settings when a record fails verification.

The trial compared targeted source lines with on-demand lookup. The [summary](../evidence/tables/Recall-summary.csv) and [per-turn accounting](../evidence/tables/Recall-usage.csv) record the measured runs.
