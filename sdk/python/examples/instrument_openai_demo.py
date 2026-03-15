"""
Exemple lot7 : instrumentation automatique OpenAI.
Après instrument_openai(...), chaque appel à client.chat.completions.create()
envoie automatiquement un événement vers AI Runtime Monitor.

Prérequis : pip install openai ; backend AIRM démarré (docker compose up -d).
Clé OpenAI : définir OPENAI_API_KEY pour un appel réel ; sinon l'exemple
échoue sur l'appel LLM mais montre le flux d'instrumentation (erreur → événement error).

Depuis sdk/python :
  export PYTHONPATH=.
  python examples/instrument_openai_demo.py
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from airm_sdk import instrument_openai

# Activer l'instrumentation une seule fois au démarrage
instrument_openai(
    base_url=os.environ.get("AIRM_BASE_URL", "http://localhost:80/api"),
    org_id=os.environ.get("AIRM_ORG_ID", "org_demo"),
    project_id=os.environ.get("AIRM_PROJECT_ID", "project_demo"),
    environment=os.environ.get("AIRM_ENV", "dev"),
    app=os.environ.get("AIRM_APP", "demo-app"),
    api_key=os.environ.get("AIRM_API_KEY"),
    agent="demo-instrumented",
    default_metadata={"source": "instrument_openai_demo"},
)

# Utilisation normale du SDK OpenAI : les appels sont instrumentés automatiquement
from openai import OpenAI

def main() -> None:
    client = OpenAI()  # utilise OPENAI_API_KEY si définie
    print("Appel OpenAI chat.completions.create (instrumenté)...")
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Dis bonjour en un mot."}],
    )
    print(f"  Réponse: {resp.choices[0].message.content if resp.choices else 'n/a'}")
    print("  Un événement success a été envoyé automatiquement à AIRM.")
    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Erreur (appel LLM ou réseau): {e}", file=sys.stderr)
        print("  Un événement error/timeout a été envoyé automatiquement si l'instrumentation est active.", file=sys.stderr)
        sys.exit(1)
