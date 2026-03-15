"""
Optional extension loader for open-core.
The public repo ships community-only; a private package can extend the app.

If the package `airm_enterprise` is installed and provides a `bootstrap` module
with a `register(app)` function, it is called and can add routes and set
app.state.enterprise_extension_loaded = True for /capabilities.
If the package is absent, the app runs in community mode (no error).
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import FastAPI

logger = logging.getLogger(__name__)


def load_extensions(app: FastAPI) -> None:
    """
    Try to load the optional enterprise extension.
    On success, the extension registers its routes and sets app.state.enterprise_extension_loaded.
    On ImportError, the app continues in community mode.
    """
    app.state.enterprise_extension_loaded = False
    try:
        from airm_enterprise.bootstrap import register
        register(app)
        app.state.enterprise_extension_loaded = True
        logger.info("Enterprise extension loaded.")
    except ImportError:
        logger.debug("Enterprise extension not installed; running in community mode.")
