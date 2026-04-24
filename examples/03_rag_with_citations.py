"""
RAG pattern: pre-anonymise your document chunks before they are embedded
and stored, so the vector DB never holds raw PII. At query time, the
anonymised query goes to the model along with anonymised context. The
user-visible answer is rehydrated.

This is a minimal illustrative example — swap the embedding backend and
vector store for your stack.

    pip install httpx
    python 03_rag_with_citations.py
"""

import httpx
import json

PROXY = "http://localhost:8000"


def anonymise(text: str) -> tuple[str, str]:
    """Returns (anonymised_text, session_id)."""
    r = httpx.post(f"{PROXY}/v1/anonymize", json={"text": text, "language": "ru"})
    r.raise_for_status()
    body = r.json()
    return body["anonymized_text"], body["session_id"]


def deanonymise(text: str, session_id: str) -> str:
    r = httpx.post(
        f"{PROXY}/v1/deanonymize",
        json={"text": text, "session_id": session_id},
    )
    r.raise_for_status()
    return r.json()["original_text"]


# ── indexing side ───────────────────────────────────────────────────────────
documents = [
    "Заявка № 12345 от клиента Иванов И.П., ИИН 010101500003. Одобрено.",
    "Возврат карты 4111 1111 1111 1111 на сумму 12 000 KZT, клиент +77012345678.",
]

# At indexing time we store the anonymised form. The session IDs go with the
# chunks so we can rehydrate later.
indexed = []
for doc in documents:
    safe, sid = anonymise(doc)
    indexed.append({"text_for_embedding": safe, "session": sid, "original": doc})

# ── query side ──────────────────────────────────────────────────────────────
user_query = "Что случилось с заявкой клиента с ИИН 010101500003?"
safe_query, query_sid = anonymise(user_query)

# Your retrieval layer returns the anonymised chunks most similar to the
# anonymised query. We simulate that here.
retrieved = indexed[:1]

# Assemble a prompt from anonymised pieces only.
prompt = (
    "Контекст:\n"
    + "\n".join(f"- {c['text_for_embedding']}" for c in retrieved)
    + f"\n\nВопрос: {safe_query}\n"
)

# Call the proxy's chat endpoint — the model sees only placeholders.
llm_call = httpx.post(
    f"{PROXY}/v1/chat/completions",
    json={
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
    },
    timeout=60,
)
llm_call.raise_for_status()
raw_answer = llm_call.json()["choices"][0]["message"]["content"]

# Rehydrate with the query session (the proxy auto-rehydrates for
# /chat/completions; this extra pass is just for illustration when you
# assemble prompts manually).
print(raw_answer)
