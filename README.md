# LLM Guard

A reversible PII anonymization proxy between your applications and external LLM providers.
OpenAI-compatible API. Focused on Kazakhstan and Russia personal-identifier formats that
off-the-shelf PII libraries don't cover.

> **Status:** reference implementation, not yet deployed in production. Intended as a
> starting point for teams that need LLM access without letting raw PII leave their tenant.

## What it does

1. Your app sends a chat-completion request to LLM Guard (same contract as OpenAI).
2. LLM Guard scans the prompt, replaces PII with stable placeholders (`[KZ_IIN_1]`,
   `[BANK_CARD_2]`, ...), keeps the mapping in an in-memory vault bound to the request.
3. The cleaned prompt goes upstream to the configured model.
4. The model's response comes back, LLM Guard restores the originals from the vault,
   and the caller gets human-readable content.
5. The vault session expires (TTL, default 3600 s). Nothing long-lived stays around.

## Recognizers

Built on [Microsoft Presidio](https://microsoft.github.io/presidio/) with custom
recognizers added for formats Presidio doesn't ship with:

| Entity          | Validation                                              |
| --------------- | ------------------------------------------------------- |
| `KZ_IIN`        | 12 digits, date of birth, century/gender, control digit |
| `KZ_BIN`        | 12 digits, organization type, month, control digit      |
| `KZ_PHONE`      | `+7 7XX ...` patterns                                   |
| `KZ_ID_CARD`    | 9-digit national ID card number                         |
| `RU_PASSPORT`   | 4 + 6 digit format                                      |
| `RU_SNILS`      | 11 digits with Russian control digit algorithm          |
| `RU_INN`        | 10- and 12-digit variants with checksum                 |
| `RU_PHONE`      | `+7 9XX ...` patterns                                   |
| `BANK_CARD`     | 13–19 digits, Luhn check                                |
| `EMAIL`         | RFC 5322-ish                                            |
| `IP_ADDRESS`    | IPv4                                                    |
| `DATE_OF_BIRTH` | Common RU/KZ date formats                               |
| `IBAN`          | 15–34 chars, country + checksum                         |
| `US_SSN`        | 9 digits, US format                                     |
| `PERSON`        | spaCy NER (ru + en)                                     |

Each custom recognizer lives in
[`backend/llmguard/recognizers/`](backend/llmguard/recognizers) and is independently
testable.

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

- **Proxy** — `backend/llmguard/api/server.py` — the only component that holds the
  upstream API key.
- **Anonymizer** — `backend/llmguard/core/anonymizer.py` — runs the recognizer registry
  over the prompt, allocates placeholders.
- **Vault** — `backend/llmguard/core/vault.py` — thread-safe, per-request session with
  TTL. No global state across callers.
- **SQLite log** — request/response stats for the admin UI and audit.

## Quick start

Requires Python 3.10–3.12 and Node 20+.

```bash
# 1. Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
python3 -m spacy download ru_core_news_sm
python3 -m spacy download en_core_web_lg
uvicorn llmguard.api.server:app --host 0.0.0.0 --port 8000 --reload

# 2. Frontend (in a separate shell)
cd frontend
npm install
npm run dev
# open http://localhost:5173
```

Docker alternative:

```bash
docker compose up -d
# backend:  http://localhost:8000
# frontend: http://localhost:3000
```

## API

OpenAI-compatible chat completions:

```bash
curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role":"user","content":"Клиент Иванов, ИИН 010101500003"}]
  }'
```

Standalone anonymize / deanonymize for non-chat flows:

```bash
curl -s -X POST http://localhost:8000/v1/anonymize \
  -H 'Content-Type: application/json' \
  -d '{"text":"ИИН 010101500003, тел +7 701 234 56 78"}'
# → {"anonymized_text":"ИИН [KZ_IIN_1], тел [KZ_PHONE_1]", "session_id":"..."}

curl -s -X POST http://localhost:8000/v1/deanonymize \
  -H 'Content-Type: application/json' \
  -d '{"text":"ИИН [KZ_IIN_1]", "session_id":"..."}'
# → {"original_text":"ИИН 010101500003"}
```

## Configuration

Copy `backend/config/config.example.yml` to `config.yml`. Key knobs:

- `pii.categories[].enabled` — turn recognizers on or off per deployment.
- `pii.categories[].threshold` — minimum confidence score before an entity is replaced.
- `pii.whitelist` — literal strings that must **not** be anonymized (your own company
  name, product names, cities the model should keep seeing).
- `pii.blacklist` — strings that must **always** be anonymized.
- `endpoints` — upstream LLM endpoints the proxy can forward to.

## Tests

```bash
cd backend
python3 -m pytest tests/ -v
```

Tests use synthetic PII values with valid structural checksums, e.g. ИИН
`010101500003` (date 01.01.2001, male 21st century, serial 0000). No real
identifiers are included in any fixture.

## License

Geek Partners Labs — released for community use under the terms in `LICENSE`.
