"""
AIRM SDK - Client Python minimal pour envoyer des événements LLM vers AI Runtime Monitor.
"""
from airm_sdk.client import AIRMClient
from airm_sdk.instrumentation import (
    instrument_openai,
    wrap_openai,
    auto_instrument_openai,
    wrap_anthropic,
    wrap_litellm,
    get_wrapper_names,
    get_wrapper_description,
)

__all__ = [
    "AIRMClient",
    "instrument_openai",
    "wrap_openai",
    "auto_instrument_openai",
    "wrap_anthropic",
    "wrap_litellm",
    "get_wrapper_names",
    "get_wrapper_description",
]
__version__ = "0.1.0"
