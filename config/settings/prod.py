"""Продакшн (Render). Стартує лише з явно заданими секретами.

Ні сесій, ні CSRF-кук, ні адмінки тут немає — API лише читає JSON-довідники.
"""

from .base import *  # noqa: F403
from .base import env_bool, env_list, env_str, require_env

DEBUG = False

SECRET_KEY = require_env("DJANGO_SECRET_KEY")

# Render сам дає публічний хост; його додаємо до ALLOWED_HOSTS автоматично.
ALLOWED_HOSTS = env_list(
    "DJANGO_ALLOWED_HOSTS",
    (".onrender.com", "localhost", "127.0.0.1"),
)
RENDER_EXTERNAL_HOSTNAME = env_str("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# Render завершує TLS на проксі й передає X-Forwarded-Proto.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
# Health check Render не має впасти в 301, навіть якщо проксі не передав протокол.
SECURE_REDIRECT_EXEMPT = [r"^api/health/?$"]
# HSTS вмикати лише на власному домені, не на спільному *.onrender.com.
SECURE_HSTS_SECONDS = int(env_str("DJANGO_SECURE_HSTS_SECONDS", "0"))
