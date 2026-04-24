# Roadmap

A non-exhaustive list of what's shipped, what's next, and what we will only
build if there's demand.

## Shipped (v0.1 — reference implementation)

- [x] OpenAI-compatible `/v1/chat/completions` proxy
- [x] `/v1/anonymize` and `/v1/deanonymize` for non-chat pipelines
- [x] Custom recognisers for KZ_IIN, KZ_BIN, KZ_PHONE, KZ_ID_CARD
- [x] Custom recognisers for RU_INN, RU_SNILS, RU_PASSPORT, RU_PHONE
- [x] BANK_CARD with Luhn, IBAN, IP_ADDRESS, DATE_OF_BIRTH, US_SSN
- [x] spaCy-based PERSON recognition (ru + en)
- [x] Per-request session vault with TTL
- [x] Admin UI (React + shadcn/ui): endpoints, category toggles,
      thresholds, logs, stats, monitoring, playground, custom rules
- [x] SQLite audit log
- [x] Docker Compose for one-command local run

## Next (v0.2)

- [ ] **Pluggable session store** — Redis / Postgres / memcached backends
      for multi-instance deployments. In-memory vault remains the default.
- [ ] **Per-caller policies** — different allowlists, thresholds and
      recogniser sets per authenticated client app.
- [ ] **Structured-output safety** — don't leak real values through tool
      call arguments or JSON-mode fields.
- [ ] **Anthropic Messages API surface** alongside OpenAI-compatible.
- [ ] **Prometheus metrics** — per-category counts, latency histograms.
- [ ] **Benchmarks suite** — publish numbers across representative
      workloads so users can size their deployment.

## Under consideration

Build if there's demand (open an issue if you need one):

- Additional locale recognisers: UZ, BY, TJ, AM, KG, TR, AZ.
- Streaming responses (`stream=true`) with incremental rehydration.
- Policy-as-code: YAML/JSON rules engine for "if role=X then …".
- GraphQL surface for introspection-heavy apps.
- Anonymised-only retention for structured audit without raw PII anywhere.

## Out of scope (intentionally)

- Prompt-injection defence beyond what PII redaction gives you
  indirectly. Use a dedicated guard for that — they solve different
  problems.
- Output-side moderation / toxicity filtering. LLM Guard is about
  **identifiers**, not content policy.
- Hosted SaaS offering. This is a self-hosted proxy by design.
