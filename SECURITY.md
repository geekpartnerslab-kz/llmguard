# Security policy

## Reporting a vulnerability

Please do **not** open a public GitHub issue for security problems.

Email `security@geekpartnerslab.kz` with:

- A description of the issue.
- A minimal reproducer.
- The commit SHA you tested against.
- Your preferred disclosure timeline.

We'll acknowledge within 3 business days and coordinate a fix and
disclosure date with you.

## Threat model (what this project protects against, and what it doesn't)

**Does protect against:**

- PII (ИИН, БИН, СНИЛС, ИНН, passports, cards, phones, emails, IPs) leaving
  your tenant in a prompt to an external LLM.
- Placeholder collisions across concurrent requests — vault is per-request,
  not global.
- Recogniser false-positives on common patterns — validated by control
  digits where the standard defines one.

**Does not protect against:**

- PII already stored in plaintext at the source (CRM, logs, exports,
  database dumps). LLM Guard is a prompt-layer control, not a data-at-rest
  control.
- Prompt-injection attacks on the upstream model. Use a dedicated guard for
  that.
- Output-side policy (toxicity, hallucination, jailbreaks). Different tool.
- PII expressed in a form no recogniser is configured for. Run the included
  admin UI's "playground" against a sample of your real data and enable
  additional recognisers where needed.

## Hardening guidance for production deployments

1. **Proxy is the only component with the upstream API key.** Clients
   authenticate to the proxy, the proxy authenticates to the provider.
2. **Run inside your security perimeter.** Network ACLs should permit
   only the proxy to reach `api.openai.com` / `api.anthropic.com` /
   wherever the model lives.
3. **Disable the admin UI in production** or gate it behind SSO. It is
   a management surface; do not expose it on a public IP.
4. **TLS end-to-end.** Terminate TLS at your reverse proxy, re-encrypt
   to LLM Guard, TLS again to the upstream provider.
5. **Session vault TTL.** Default 3600 s. Lower it if your workload is
   latency-tolerant.
6. **Rotate the upstream API key on a schedule.** The key lives in
   config or env — rotating it requires only a restart.
7. **Log what the proxy saw.** The SQLite audit log is the floor —
   ship it to your SIEM for durable retention.
8. **Do not persist the session vault** unless you have classified the
   store at the same level as the originals.

## Known limitations

- The bundled session vault is in-memory. Running multiple instances
  behind a load balancer requires session affinity until the pluggable
  store lands (see [ROADMAP.md](./ROADMAP.md)).
- PERSON recognition is model-based (spaCy NER). It will miss unusual
  transliterations and may over-match common nouns. Use the whitelist
  to protect your own brand names.
