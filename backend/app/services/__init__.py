# Re-export from core for backward compatibility; new code should use app.core.services.
from app.core.services.event_service import event_service

__all__ = ["event_service"]
