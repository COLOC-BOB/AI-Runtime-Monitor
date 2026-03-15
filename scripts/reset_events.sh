#!/usr/bin/env bash
# Vide la table llm_events (reset avant réinjection).
# Usage : depuis la racine du projet : ./scripts/reset_events.sh
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"
if [ -f .env ]; then set -a; source .env; set +a; fi
POSTGRES_USER="${POSTGRES_USER:-airm}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD requis}"
POSTGRES_DB="${POSTGRES_DB:-airm_lot0}"
docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < "$SCRIPT_DIR/reset_events.sql"
echo "Table llm_events vidée."
