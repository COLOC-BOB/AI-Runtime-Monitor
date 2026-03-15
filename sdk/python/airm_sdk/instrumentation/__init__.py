"""
Instrumentation multi-SDK (lot7 + lot13 + lot14).
Wrappers explicites vers POST /ingest/llm.
"""
from airm_sdk.instrumentation.openai import instrument_openai, wrap_openai, auto_instrument_openai
from airm_sdk.instrumentation.anthropic import wrap_anthropic
from airm_sdk.instrumentation.litellm import wrap_litellm
from airm_sdk.instrumentation.registry import get_wrapper_names, get_wrapper_description

__all__ = [
    "instrument_openai",
    "wrap_openai",
    "auto_instrument_openai",
    "wrap_anthropic",
    "wrap_litellm",
    "get_wrapper_names",
    "get_wrapper_description",
]
