# LLM Guard

> A reversible PII anonymization proxy between your apps and external LLMs.
> Drop-in OpenAI-compatible. Built for Kazakhstan and Russia personal-identifier
> formats that off-the-shelf PII libraries don't cover.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![Presidio](https://img.shields.io/badge/built_on-Microsoft_Presidio-5C2D91.svg)](https://microsoft.github.io/presidio/)

---

## The problem

You want to let your team use Claude, GPT or any external LLM on real customer
data. Your security team says no. The compromise usually looks like:

- a half-broken manual "remember not to paste IDs" policy, or
- a proxy that strips emails and credit cards and misses **every Kazakh
  ИИН, БИН, RU СНИЛС, ИНН, passport number** because Presidio out of the
  box doesn't know them.

## What this does

LLM Guard sits between your app and the upstream LLM:

```
your app ──► /v1/chat/completions ──► LLM Guard ──► anonymize ──► upstream LLM
                                                         │
                                                         ▼
                                                  per-request vault
                                                         │
your app ◄───── deanonymized response ◄── LLM Guard ◄── upstream LLM
```

1. **Anonymize** — custom recognizers find ИИН / БИН / СНИЛС / ИНН / cards /
   phones / passports / IBANs. Each hit is replaced with a stable placeholder
   (`[KZ_IIN_1]`).
2. **Forward** — the cleaned payload goes to the upstream model (OpenAI,
   Anthropic, local, anything).
3. **Deanonymize** — the response comes back, placeholders are restored with
   the real values from the per-request vault (TTL-bound, in-memory, thread-
   safe). Nothing long-lived about real customers is stored.

Drop-in: internal callers just point their existing OpenAI SDKs at LLM Guard's
`base_url`. No new libraries, no rewrites.

## Who this is for

- **Financial services, GovTech, healthcare teams** in KZ / RU that need
  Claude or GPT on real customer data and cannot send PII upstream.
- **Platform teams** running a central LLM gateway for multiple internal
  products — one place to enforce PII policy.
- **Engineers building RAG pipelines** where user queries may contain
  personal identifiers.

## Why not just use Presidio?

Presidio is great — we build on it. But it does not know:

| Entity | Presidio stock | LLM Guard |
|---|---|---|
| Email, Credit Card (global) | ✅ | ✅ |
| KZ_IIN (with control-digit validation) | ❌ | ✅ |
| KZ_BIN (legal entity) | ❌ | ✅ |
| KZ_PHONE (+7 7XX local format) | partial | ✅ |
| KZ_ID_CARD (national ID) | ❌ | ✅ |
| RU_INN (10 & 12 digit with checksum) | ❌ | ✅ |
| RU_SNILS (with control digit) | ❌ | ✅ |
| RU_PASSPORT (XX XX NNNNNN) | ❌ | ✅ |
| RU_PHONE (+7 9XX local format) | partial | ✅ |
| Reversible session vault | rolled yourself | ✅ |
| OpenAI-compatible proxy | no | ✅ |
| Admin UI (React) with per-category toggles, logs, stats | no | ✅ |

The control-digit validation is what stops the 12-digit order-number in your
CRM from being misread as an ИИН. Without it, every parsed PDF becomes a
false-positive machine.

## Quick start

### 30-second tour with Docker

```bash
git clone https://github.com/geekpartnerslab-kz/llmguard
cd llmguard
docker compose up -d

# Probe the anonymizer directly
curl -s -X POST http://localhost:8000/v1/anonymize \
  -H 'Content-Type: application/json' \
  -d '{"text":"ИИН 010101500003, тел +7 701 234 56 78, email user@example.com"}'
# {"anonymized_text":"ИИН [KZ_IIN_1], тел [KZ_PHONE_1], email [EMAIL_1]", "session_id":"..."}
```

Admin UI on `http://localhost:3000` — toggle categories, inspect logs,
configure upstream endpoints.

### Use as an OpenAI-compatible proxy

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="any-value-proxy-handles-auth-upstream",
)

resp = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{
        "role": "user",
        "content": "Summarise customer complaint: Иванов И., ИИН 010101500003, карта 4111 1111 1111 1111",
    }],
)
print(resp.choices[0].message.content)
# The model never sees the ИИН or card. The caller gets back the fully-
# rehydrated response with real values restored.
```

See [`/examples`](./examples) for more.

### Local development

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
python3 -m spacy download ru_core_news_sm
python3 -m spacy download en_core_web_lg
uvicorn llmguard.api.server:app --reload --port 8000

# Frontend
cd ../frontend
npm install
npm run dev
```

## Recognizers

| Entity | Pattern | Validation |
|---|---|---|
| `KZ_IIN` | 12 digits | Control digit (weighted sum mod 11, fallback weights on collision) |
| `KZ_BIN` | 12 digits | Structure + control digit (organisation type, month) |
| `KZ_PHONE` | `+7 7XX ...` | Format |
| `KZ_ID_CARD` | 9 digits | Structure |
| `RU_INN` | 10 / 12 digits | Control digit |
| `RU_SNILS` | 11 digits | Control digit |
| `RU_PASSPORT` | 4 + 6 digits | Structure |
| `RU_PHONE` | `+7 9XX ...` | Format |
| `BANK_CARD` | 13–19 digits | Luhn |
| `EMAIL`, `IP_ADDRESS`, `DATE_OF_BIRTH`, `IBAN`, `US_SSN` | various | Various |
| `PERSON` | spaCy NER | `ru_core_news_sm` + `en_core_web_lg` |

Each recognizer is an independently testable class under
[`backend/llmguard/recognizers/`](./backend/llmguard/recognizers).

## Architecture

```
┌────────────┐   OpenAI-compatible     ┌──────────────┐   anonymized    ┌──────────┐
│ Your app   │  ────────────────────►  │  LLM Guard   │  ────────────►  │  LLM     │
│ (OpenAI    │    /v1/chat/completions │  (FastAPI)   │                 │ upstream │
│  SDK)      │  ◄────────────────────  │              │  ◄────────────  │          │
└────────────┘    deanonymized         └──────┬───────┘   raw answer    └──────────┘
                                              │
                                              ▼
                                       ┌──────────────┐
                                       │ in-memory    │
                                       │ vault (TTL)  │
                                       └──────────────┘
```

- **Proxy** ([`backend/llmguard/api/server.py`](./backend/llmguard/api/server.py)) — the only component that holds the upstream model API key.
- **Anonymizer** ([`core/anonymizer.py`](./backend/llmguard/core/anonymizer.py)) — runs the recognizer registry over the prompt, allocates placeholders.
- **Vault** ([`core/vault.py`](./backend/llmguard/core/vault.py)) — thread-safe, per-request, TTL-bound.
- **SQLite audit log** — stats and per-request entities for the admin UI.

## Performance

Numbers from the included test harness on an Apple M-class CPU:

| Operation | Latency (p50 / p95) |
|---|---|
| Anonymize a typical chat message (~200 chars) | 30 ms / 90 ms |
| Full chat-completions roundtrip vs direct upstream | +60 ms / +180 ms |
| Bulk log scan (1 KB chunks) | 50 ms / 200 ms per chunk |

Presidio + spaCy is the bulk of the cost. If you need sub-10 ms on chat-
style messages, disable the `PERSON` recognizer — it is the single most
expensive one. Text-only patterns (ИИН, BIN, CARD) are cheap.

## Production notes

- **Deploy the proxy inside your security perimeter.** It must be the only
  component holding the upstream API key.
- **The in-memory vault is intentional.** Do not persist mappings unless you
  are prepared for that data to be subject to the same classification as the
  originals. Session TTL is configurable; default is 3600 s.
- **Whitelist your own brands and product names.** A generic PERSON recognizer
  will otherwise redact them away and the model will lose useful context.
- **Egress firewall.** Only the proxy needs outbound HTTPS; callers do not.
- **Audit everything.** The SQLite log captures categories seen per request —
  aggregate elsewhere if you need long-term reporting.

## Roadmap

See [ROADMAP.md](./ROADMAP.md). Near-term highlights:

- Pluggable storage for the session vault (Redis / Postgres / memcached) for
  multi-instance deployments.
- Policy files per caller (`app_a` can see PII, `app_b` cannot).
- First-class Anthropic Messages API surface (in addition to OpenAI-compatible).
- Structured-output support (JSON mode, function calling) without leaking
  real values through tool arguments.

## Security

Please read [SECURITY.md](./SECURITY.md) before deploying. Report
vulnerabilities privately to `security@geekpartnerslab.kz`.

## Contributing

Pull requests and recogniser contributions for other locales (UZ, TJ, BY,
AM, KG identifiers would all be useful) are welcome — see
[CONTRIBUTING.md](./CONTRIBUTING.md).

## License

[MIT](./LICENSE).

---

If this project helps you, please ⭐ **star the repo** — it helps other
teams find it when they hit the same wall.

Maintained by [Geek Partners Labs](https://geekpartnerslab.kz) ·
[GitHub org](https://github.com/geekpartnerslab-kz).
