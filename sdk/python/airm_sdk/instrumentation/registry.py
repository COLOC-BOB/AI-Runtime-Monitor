"""
Registre minimal des wrappers d'instrumentation (lot14).
Permet de lister les SDK supportés sans logique magique.
"""

# Noms des wrappers disponibles (pour doc / discovery)
AVAILABLE_WRAPPERS = ["openai", "anthropic", "litellm"]

# Description courte par wrapper (pour doc)
WRAPPER_DESCRIPTION = {
    "openai": "wrap_openai(client, base_url, api_key) — chat.completions.create (non-streaming)",
    "anthropic": "wrap_anthropic(client, base_url, api_key) — messages.create (non-streaming)",
    "litellm": "wrap_litellm(base_url, api_key) — patch global litellm.completion (non-streaming)",
}


def get_wrapper_names() -> list[str]:
    """Retourne la liste des noms de wrappers disponibles."""
    return list(AVAILABLE_WRAPPERS)


def get_wrapper_description(name: str) -> str | None:
    """Retourne la description du wrapper ou None."""
    return WRAPPER_DESCRIPTION.get(name)
