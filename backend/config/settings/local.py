"""Local development settings for CompSciTrail."""
from .base import *  # noqa: F401, F403
from .base import _env_bool, _env_list

DEBUG = _env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
