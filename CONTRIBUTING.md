# Contributing

Thanks for looking. LLM Guard is a small, focused project and we welcome
contributions that keep it that way.

## What's especially useful

**New locale recognisers.** If you can write a recogniser for your country's
national identifier formats (UZ, BY, TJ, AM, KG, TR, AZ would all be
valuable), please do. Follow the pattern of
[`backend/llmguard/recognizers/kz_iin.py`](./backend/llmguard/recognizers/kz_iin.py)
— a pattern + context words + a `_validate_*` function.

**Fixes.** Bugs in recognition, regex that over- or under-matches, missing
validation steps, race conditions in the vault — all welcome.

**Docs.** If something in the README or examples is wrong, confusing, or
missing, a PR or issue is welcome.

## What we will push back on

- Features that make the proxy slower for everyone to serve a niche case.
  Plumb them in behind a config flag.
- Anything that creates a new long-lived store of original PII values. The
  TTL-bound in-memory vault is deliberate.
- Scope creep into prompt-injection or toxicity filtering. Those are
  separate projects.

## Dev setup

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
python3 -m spacy download ru_core_news_sm
python3 -m spacy download en_core_web_lg

# Run tests
python3 -m pytest tests/ -v

# Run the server
uvicorn llmguard.api.server:app --reload --port 8000

# Frontend (separate shell)
cd ../frontend
npm install
npm run dev
```

## Adding a recogniser — checklist

1. `backend/llmguard/recognizers/<locale>_<entity>.py` — one class, one
   regex, one `_validate_*` function.
2. `backend/tests/test_recognizers/test_<locale>.py` — at minimum: a
   valid sample, an invalid-control-digit sample, an out-of-range
   sample, a false-positive that should be rejected.
3. Register in `backend/llmguard/recognizers/registry.py` in
   `ALL_RECOGNIZERS`.
4. Add to `backend/config/config.example.yml` with `enabled: false` by
   default so existing deployments don't change behaviour on upgrade.
5. Add a row to the table in the README.
6. Test vectors in examples/04 updated if the new entity is relevant.

## Pull requests

- One thing per PR.
- Tests pass (`python3 -m pytest tests/ -v`).
- No real PII anywhere, including in test fixtures. Use synthetic
  values with valid structural checksums.
- Commit messages in the imperative mood ("Add BY national ID
  recogniser").

## Issues

Please include:

- Version (commit SHA).
- A minimal reproducer — ideally a `curl` against `/v1/anonymize`.
- What you expected vs what happened.

Do **not** report suspected security issues in public issues. See
[SECURITY.md](./SECURITY.md).
