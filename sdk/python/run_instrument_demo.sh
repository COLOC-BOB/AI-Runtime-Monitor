#!/bin/bash
# Lance l'exemple instrument_openai_demo dans un venv (créé si besoin).
# Usage : depuis sdk/python : ./run_instrument_demo.sh
# Prérequis : sudo apt install python3.12-venv
set -e
cd "$(dirname "$0")"
VENV=".venv"
if [ ! -f "$VENV/bin/activate" ]; then
  echo "Création du venv dans $VENV..."
  python3 -m venv "$VENV" || {
    echo "Échec. Installez le support venv : sudo apt install python3.12-venv"
    exit 1
  }
fi
source "$VENV/bin/activate"
pip install -q -e . openai
export PYTHONPATH=.
if [ -n "$AIRM_BASE_URL" ]; then
  echo "AIRM_BASE_URL=$AIRM_BASE_URL"
else
  export AIRM_BASE_URL="${AIRM_BASE_URL:-http://localhost:80/api}"
fi
if [ -z "$AIRM_ORG_ID" ]; then export AIRM_ORG_ID="org_demo"; fi
if [ -z "$AIRM_PROJECT_ID" ]; then export AIRM_PROJECT_ID="project_demo"; fi
echo "Lancement de examples/instrument_openai_demo.py ..."
python examples/instrument_openai_demo.py
