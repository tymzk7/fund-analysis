# Pipeline contract (offline PoC)

Adapters are zero-argument callables returning an Observation. Each is invoked independently. Validation failures suppress the observation from the output; exception messages are not published. The JSON contains a schema version, generation time, expected date/status and per-fund results. The status "validated" means local field validation only, not independent official reconciliation or proof of live retrieval.

Remaining gates: exact source-specific adapters, approved access, persisted attempt metadata and evidence, independent reconciliation, verified calendar, strict required fund set, atomic output and scheduled workflow. No real data or personal holdings are included. Do not use this PoC as a production report source.
