#!/bin/bash
# Test lot10 : trace + span + log_llm_call. Fonctionne sans jq (utilise python pour parser le JSON).
set -e
cd "$(dirname "$0")/.."
API="${API_BASE:-http://localhost:80/api}"
KEY="${AIRM_API_KEY:-}"

if [ -z "$KEY" ]; then
  echo "Définir AIRM_API_KEY (clé multi-tenant). Exemple : export AIRM_API_KEY=airm_xxx"
  exit 1
fi

echo "=== 0. Attendre que le backend réponde (éviter 502) ==="
for i in 1 2 3 4 5 6 7 8 9 10; do
  if curl -s -o /dev/null -w "%{http_code}" "$API/health" 2>/dev/null | grep -q 200; then
    echo "Backend prêt."
    break
  fi
  if [ "$i" -eq 10 ]; then
    echo "Le backend ne répond pas après 10 s. Vérifier : docker compose ps && curl -s $API/health"
    exit 1
  fi
  echo "Attente backend... ($i/10)"
  sleep 1
done

echo ""
echo "=== 1. Créer une trace ==="
RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/traces" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $KEY" \
  -d '{"name":"Test lot10"}')
HTTP=$(echo "$RESP" | tail -n1)
BODY=$(echo "$RESP" | sed '$d')
echo "HTTP $HTTP"
echo "$BODY" | python3 -m json.tool 2>/dev/null || echo "$BODY"
if [ "$HTTP" != "200" ]; then echo "Échec création trace"; exit 1; fi
TRACE_ID=$(echo "$BODY" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('trace_id', ''))
except Exception:
    print('')
" 2>/dev/null)
if [ -z "$TRACE_ID" ]; then echo "trace_id introuvable dans la réponse. Body: $BODY"; exit 1; fi
echo "trace_id=$TRACE_ID"

echo ""
echo "=== 2. Créer un span ==="
RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/traces/$TRACE_ID/spans" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $KEY" \
  -d '{"type":"llm_call","name":"GPT-4"}')
HTTP=$(echo "$RESP" | tail -n1)
BODY=$(echo "$RESP" | sed '$d')
echo "HTTP $HTTP"
echo "$BODY" | python3 -m json.tool 2>/dev/null || echo "$BODY"
if [ "$HTTP" != "200" ]; then echo "Échec création span"; exit 1; fi
SPAN_ID=$(echo "$BODY" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('span_id', ''))
except Exception:
    print('')
" 2>/dev/null)
if [ -z "$SPAN_ID" ]; then echo "span_id introuvable. Body: $BODY"; exit 1; fi
echo "span_id=$SPAN_ID"

echo ""
echo "=== 3. Enregistrer appel LLM (POST /spans/.../llm) ==="
RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/spans/$SPAN_ID/llm" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $KEY" \
  -d '{"messages":[{"role":"user","content":"Hi"}],"completion":{"model":"gpt-4","response":"Hello!","prompt_tokens":10,"completion_tokens":5,"finish_reason":"stop"}}')
HTTP=$(echo "$RESP" | tail -n1)
BODY=$(echo "$RESP" | sed '$d')
echo "HTTP $HTTP"
echo "$BODY"
if [ "$HTTP" != "200" ]; then echo "Échec log_llm_call"; exit 1; fi

echo ""
echo "=== 4. Vérifier en base (llm_messages, llm_completions) ==="
if docker compose exec -T backend python3 -c "
from app.db.session import SessionLocal
from app.models.llm_message import LLMMessage
from app.models.llm_completion import LLMCompletion
db = SessionLocal()
print('llm_messages:', db.query(LLMMessage).count())
print('llm_completions:', db.query(LLMCompletion).count())
db.close()
" 2>/dev/null; then
  true
else
  echo "(Ignoré si backend non lancé en conteneur ou commande exec indisponible)"
fi

echo ""
echo "=== 5. Détail trace (doit contenir llm pour le span) ==="
curl -s "$API/traces/$TRACE_ID" -H "X-API-Key: $KEY" | python3 -m json.tool

echo ""
echo "=== Test lot10 OK ==="
