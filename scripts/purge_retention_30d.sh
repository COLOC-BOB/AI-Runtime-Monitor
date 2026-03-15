#!/usr/bin/env bash
# Purge rétention 30 jours - à lancer par cron système sur le VPS.
# Prérequis : .env chargé (POSTGRES_* ou DATABASE_URL).
# Usage : depuis la racine du projet avec docker compose
#   ./scripts/purge_retention_30d.sh
# Ou avec variables d'environnement :
#   POSTGRES_USER=airm POSTGRES_PASSWORD=... POSTGRES_DB=airm_lot0 ./scripts/purge_retention_30d.sh

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

POSTGRES_USER="${POSTGRES_USER:-airm}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD requis}"
POSTGRES_DB="${POSTGRES_DB:-airm_lot0}"

docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < "$SCRIPT_DIR/purge_retention_30d.sql"
