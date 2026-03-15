"""
Business constants (lot6): normalized statuses and error types.
"""
from typing import Literal

# LLM event status (controlled list)
EVENT_STATUS_SUCCESS = "success"
EVENT_STATUS_ERROR = "error"
EVENT_STATUS_TIMEOUT = "timeout"
EVENT_STATUS_CANCELLED = "cancelled"

EventStatus = Literal["success", "error", "timeout", "cancelled"]
EVENT_STATUS_VALUES: tuple[str, ...] = ("success", "error", "timeout", "cancelled")

# Optional business error type (for analytics)
ERROR_TYPE_RATE_LIMIT = "rate_limit"
ERROR_TYPE_AUTH = "auth_error"
ERROR_TYPE_PROVIDER = "provider_error"
ERROR_TYPE_NETWORK = "network_error"
ERROR_TYPE_TIMEOUT = "timeout"
ERROR_TYPE_UNKNOWN = "unknown"

ErrorType = Literal["rate_limit", "auth_error", "provider_error", "network_error", "timeout", "unknown"]
ERROR_TYPE_VALUES: tuple[str, ...] = ("rate_limit", "auth_error", "provider_error", "network_error", "timeout", "unknown")
