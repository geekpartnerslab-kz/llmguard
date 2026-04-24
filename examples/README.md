# LLM Guard — examples

Four self-contained examples. Run `docker compose up -d` from the repo root
first. Every example assumes the proxy is on `http://localhost:8000`.

| File | What it shows |
|---|---|
| [`01_curl_anonymize.sh`](./01_curl_anonymize.sh) | Direct `/v1/anonymize` and `/v1/deanonymize` without an LLM in the loop. |
| [`02_openai_sdk.py`](./02_openai_sdk.py) | OpenAI Python SDK pointed at LLM Guard — one-line swap. |
| [`03_rag_with_citations.py`](./03_rag_with_citations.py) | RAG pipeline where the retrieval layer pre-anonymises documents. |
| [`04_prompt_injection_test.py`](./04_prompt_injection_test.py) | Sanity test: the model cannot leak real values because it never sees them. |

All test IDs in these files are synthetic (e.g. ИИН `010101500003` has a
valid checksum but represents nobody real — it is a test vector).
