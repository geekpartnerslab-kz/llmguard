"""
OpenAI Python SDK → LLM Guard proxy → upstream LLM.

Only one line differs from a vanilla OpenAI setup: base_url.

    pip install openai
    python 02_openai_sdk.py
"""

from openai import OpenAI

client = OpenAI(
    # Point the SDK at LLM Guard instead of api.openai.com. The proxy is
    # the only component that holds the upstream API key (configured in
    # admin UI or config.yml).
    base_url="http://localhost:8000/v1",
    # Any value — LLM Guard ignores the client token and uses its own
    # configured upstream credentials.
    api_key="sk-noop",
)

MESSAGE = (
    "Помоги сформулировать отказ по заявке клиента. "
    "Имя: Иванов Иван Петрович. ИИН 010101500003. "
    "Карта 4111 1111 1111 1111. "
    "Причина отказа: недостаточная кредитная история."
)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Отвечай по-русски, вежливо, без персональных данных в промпте."},
        {"role": "user", "content": MESSAGE},
    ],
    temperature=0.3,
)

# The model never saw the ИИН or card — only [KZ_IIN_1] and [BANK_CARD_1]
# placeholders. LLM Guard restored the originals in the reply on the way
# back to the client.
print(response.choices[0].message.content)
