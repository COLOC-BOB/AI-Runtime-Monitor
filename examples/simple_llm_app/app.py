"""
Example: simple LLM instrumentation with AI Runtime Monitor.

Run with:
  pip install airm-sdk
  export AIRM_API_KEY="airm_..."   # from bootstrap_tenant.py
  python app.py

Then open http://localhost and go to Traces to see the run.
"""
import os
import time

from airm_sdk import AIRMClient


def fake_llm(prompt: str) -> str:
    """Simulates an LLM call (replace with your real model)."""
    time.sleep(0.3)
    return "response to: " + prompt


def main() -> None:
    api_key = os.environ.get("AIRM_API_KEY")
    if not api_key:
        print("Set AIRM_API_KEY (from bootstrap_tenant.py).")
        return

    client = AIRMClient(
        base_url=os.environ.get("AIRM_BASE_URL", "http://localhost/api"),
        org_id="org_demo",
        project_id="project_demo",
        api_key=api_key,
    )

    with client.trace("generate_answer"):
        result = fake_llm("What is AI Runtime Monitor?")
        print(result)


if __name__ == "__main__":
    main()
