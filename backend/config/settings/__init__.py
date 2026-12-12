"""Settings package selector based on DJANGO_ENV."""
import os

_ENVIRONMENT = os.getenv("DJANGO_ENV", "local").strip().lower()

if _ENVIRONMENT == "production":
    from .production import *  # noqa: F401, F403
else:
    from .local import *  # noqa: F401, F403
