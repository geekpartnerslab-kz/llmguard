#!/usr/bin/env bash
# Direct anonymize / deanonymize, no LLM in the loop.
set -euo pipefail

BASE="${BASE:-http://localhost:8000}"

echo "── anonymize ──"
RESPONSE=$(curl -sS -X POST "$BASE/v1/anonymize" \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "Клиент Иванов И., ИИН 010101500003, карта 4111 1111 1111 1111, тел +77012345678, email user@example.com",
    "language": "ru"
  }')

echo "$RESPONSE" | python3 -m json.tool

SESSION=$(echo "$RESPONSE" | python3 -c 'import sys,json; print(json.load(sys.stdin)["session_id"])')
ANON=$(echo "$RESPONSE"    | python3 -c 'import sys,json; print(json.load(sys.stdin)["anonymized_text"])')

echo
echo "── sent to upstream model (placeholders only) ──"
echo "$ANON"

echo
echo "── deanonymize ──"
curl -sS -X POST "$BASE/v1/deanonymize" \
  -H 'Content-Type: application/json' \
  -d "{\"text\": \"$ANON\", \"session_id\": \"$SESSION\"}" \
  | python3 -m json.tool
