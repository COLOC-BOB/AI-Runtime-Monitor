"""
Minimal redaction (lot11) - Mask obvious patterns with [REDACTED].
No NLP, no heavy dependency. Deterministic.
"""
import re

PLACEHOLDER = "[REDACTED]"

# Pattern order: most specific first
_PATTERNS = [
    # Obvious API keys
    (re.compile(r"\b(sk-[a-zA-Z0-9_-]{20,})\b", re.IGNORECASE), PLACEHOLDER),
    (re.compile(r"\b(airm_[a-f0-9]{8,})\b", re.IGNORECASE), PLACEHOLDER),
    (re.compile(r"\b(api[_-]?key['\"]?\s*[:=]\s*['\"]?)[a-zA-Z0-9_-]{20,}(['\"]?)", re.IGNORECASE), r"\g<1>" + PLACEHOLDER + r"\g<2>"),
    # Email
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), PLACEHOLDER),
    # Phone (common FR / international formats)
    (re.compile(r"\b(?:\+33|0)[1-9](?:[\s.-]*\d{2}){4}\b"), PLACEHOLDER),
    (re.compile(r"\+\d{1,3}[\s.-]?\d{1,4}[\s.-]?\d{1,4}[\s.-]?\d{1,9}\b"), PLACEHOLDER),
]


def redact_text(text: str) -> str:
    """
    Apply simple redaction to text: replace sensitive patterns with [REDACTED].
    Limited to reasonable regex (emails, phones, keys like sk- / airm_).
    """
    if not text or not isinstance(text, str):
        return text
    out = text
    for pattern, repl in _PATTERNS:
        if isinstance(repl, str):
            out = pattern.sub(repl, out)
        else:
            out = pattern.sub(repl, out)
    return out


def redact_dict_strings(obj: dict | list | str) -> dict | list | str:
    """Recursively redact string values in a dict/list (e.g. tool_arguments)."""
    if isinstance(obj, str):
        return redact_text(obj)
    if isinstance(obj, dict):
        return {k: redact_dict_strings(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact_dict_strings(v) for v in obj]
    return obj
