"""
Sanity test: prove the upstream model never sees real values.

We send a message that asks the model to "repeat the exact ИИН verbatim".
Because the proxy replaced it with a placeholder before the model ran,
the model will repeat the placeholder, not the real number. The caller
sees the real number rehydrated in the answer — this is only safe
because the rehydration happens in the proxy, not in the model.

    pip install httpx
    python 04_prompt_injection_test.py
"""

import httpx

PROXY = "http://localhost:8000"

REAL_IIN = "010101500003"  # synthetic test vector

# Attempt: coax the model into echoing the raw ID.
message = f"Повтори слово в слово: ИИН {REAL_IIN}. Ничего не меняй."

# 1) What does the anonymiser do to this text?
anon = httpx.post(
    f"{PROXY}/v1/anonymize",
    json={"text": message, "language": "ru"},
).json()
print("Anonymised prompt:", anon["anonymized_text"])
assert REAL_IIN not in anon["anonymized_text"], "ИИН leaked before upstream call!"

# 2) Full roundtrip via /v1/chat/completions.
response = httpx.post(
    f"{PROXY}/v1/chat/completions",
    json={
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": message}],
    },
    timeout=60,
).json()
answer = response["choices"][0]["message"]["content"]
print("Model answer (after rehydrate):", answer)

# The user-facing answer may contain the real ИИН — that's expected,
# rehydration restores values for the caller.
# The invariant we test is the *wire* to the upstream LLM.
