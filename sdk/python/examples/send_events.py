"""
Exemple minimal d'utilisation du SDK AIRM.
Montre : création du client, envoi d'un événement success, envoi d'un événement error.

Prérequis : backend démarré (docker compose up -d).

Depuis sdk/python :
  export PYTHONPATH=.
  python examples/send_events.py
Ou après pip install -e . :
  python examples/send_events.py
"""
import sys
from pathlib import Path

# Permettre l'import du package en développement (sans install)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from airm_sdk import AIRMClient
from airm_sdk.client import AIRMError


def main() -> None:
    client = AIRMClient(
        base_url="http://localhost:8000",
        org_id="org_demo",
        project_id="project_demo",
        environment="dev",
        app="demo-app",
    )

    # Événement success
    print("Envoi événement success...")
    client.send_event(
        provider="openai",
        model="gpt-5.4",
        operation="chat.completion",
        tokens_in=120,
        tokens_out=340,
        duration_ms=850,
        status="success",
        cost_estimated=0.0125,
        agent="assistant-demo",
        task_id="task_001",
        metadata={"feature": "test-sdk"},
    )
    print("  OK")

    # Événement error (lot6 : error_type optionnel)
    print("Envoi événement error...")
    client.send_event(
        provider="openai",
        model="gpt-5.4",
        operation="chat.completion",
        tokens_in=50,
        tokens_out=0,
        duration_ms=120,
        status="error",
        cost_estimated=0,
        error_code="rate_limit",
        error_type="rate_limit",
        metadata={"feature": "test-sdk"},
    )
    print("  OK")

    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except AIRMError as e:
        print(f"Erreur SDK: {e}", file=sys.stderr)
        if e.status_code:
            print(f"  Status: {e.status_code}", file=sys.stderr)
        if e.body:
            print(f"  Body: {e.body}", file=sys.stderr)
        sys.exit(1)
