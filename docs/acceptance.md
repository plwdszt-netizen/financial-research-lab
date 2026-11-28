# Acceptance gates v1.0

- Connectivity: record HTTP response and failures separately from data availability.
- Historical acquisition: obtain licensed public broad-index observations with source URL, retrieval date, coverage and checksum.
- Quality: reject duplicate dates, invalid prices and schema errors; compare trading calendar and independent source before marking verified.
- Statistics: reproduce descriptive historical return and drawdown on verified observations; distinguish synthetic fixtures.
- Persistence: demonstrate durable storage and retrieval of observations and provenance; no credentials in repository.
- Scheduling: bounded retries, explicit failures, no silent stale-data substitution.
- End-to-end: demonstrate actual acquisition, validation, computation, persistence and report retrieval. Code submission alone is not acceptance.

Current evidence: smoke workflow passed; CSI and SSE homepages responded; SZSE reset; historical CSV validator committed but not yet tested on actual observations. No cloud database or historical dataset verified.
