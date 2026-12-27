"""ASGI entrypoint for asynchronous servers (Uvicorn/Daphne — WebSockets & async views)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pyshop.settings")
application = get_asgi_application()
