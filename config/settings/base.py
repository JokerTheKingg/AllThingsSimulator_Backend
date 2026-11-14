"""Спільні налаштування для всіх оточень.

Цей файл не запускається сам — його імпортують ``dev.py`` і ``prod.py``.
Значення, що залежать від оточення, читаються зі змінних середовища
(локально — також із ``.env`` у корені репозиторію, див. ``.env.example``).

У проєкті **немає бази даних**: каталоги інструментів і радіостанцій лежать
у JSON-файлах усередині застосунків. ``DATABASES`` порожній, contrib-застосунки
(admin/auth/sessions/messages/staticfiles) не підключені.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# config/settings/base.py -> config/settings -> config -> корінь репозиторію
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# .env не перекриває вже виставлені змінні оточення (на Render перемагають вони).
load_dotenv(BASE_DIR / ".env", override=False)


def env_str(name: str, default: str | None = None) -> str | None:
    """Рядок зі змінної оточення; порожнє значення = не задано."""
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value


def env_bool(name: str, default: bool = False) -> bool:
    raw = env_str(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: tuple[str, ...] = ()) -> list[str]:
    """Список через кому: ``a, b`` -> ``["a", "b"]``."""
    raw = env_str(name)
    if raw is None:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# --- Безпека -------------------------------------------------------------

# У проді перекривається обов'язковим значенням, див. prod.py.
SECRET_KEY = env_str("DJANGO_SECRET_KEY", "dev-only-insecure-secret-key")

DEBUG = False

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", ("localhost", "127.0.0.1", "[::1]"))


# --- Застосунки ----------------------------------------------------------

# Тільки те, що справді потрібно API. Жодного admin/auth/sessions/contenttypes:
# вони тягнуть ORM і міграції, а бази в проєкті немає.
INSTALLED_APPS = [
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    "apps.common",
    "apps.tools",
    "apps.radio",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # CorsMiddleware — якомога вище, але після SecurityMiddleware.
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

# Шаблони потрібні лише для Swagger UI (/api/docs/). Контекст-процесори
# auth/messages прибрані разом із contrib-застосунками.
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# --- База даних ----------------------------------------------------------

# Свідомо порожньо. Дані — JSON у apps/*/data/. ORM не використовується,
# міграцій немає. Якщо колись з'явиться БД — міняється лише шар repository.
DATABASES: dict[str, dict[str, str]] = {}


# --- Локалізація ---------------------------------------------------------

LANGUAGE_CODE = "uk"
TIME_ZONE = "Europe/Kyiv"
USE_I18N = True
USE_TZ = True


# --- DRF -----------------------------------------------------------------

REST_FRAMEWORK = {
    # Каталог віддається голим масивом: пагінація зламала б контракт із фронтом.
    "DEFAULT_PAGINATION_CLASS": None,
    "PAGE_SIZE": None,
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    # Тільки JSON: Browsable API тягне шаблони й статику, які тут не потрібні.
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Без auth-застосунку DRF не має лізти в django.contrib.auth.
    "UNAUTHENTICATED_USER": None,
    # Коди помилок — стандартні DRF ({"detail": "..."}), фронт їх не читає.
    "EXCEPTION_HANDLER": "rest_framework.views.exception_handler",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "AllThingsSimulator API",
    "DESCRIPTION": (
        "Каталог мініінструментів і радіостанцій AllThingsSimulator. "
        "Контракт зафіксований у README.md; поля не перейменовувати."
    ),
    "VERSION": "1.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SORT_OPERATIONS": False,
}


# --- CORS ----------------------------------------------------------------

# Фронт за замовчуванням живе на http://localhost:8443 (Vite, див. AGENTS.md
# фронтового репозиторію). Прод-адресу фронту додають через env.
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS",
    (
        "http://localhost:8443",
        "http://127.0.0.1:8443",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ),
)

# Для прев'ю-деплоїв (Vercel/Netlify) зручніше регуляркою, напр.
# CORS_ALLOWED_ORIGIN_REGEXES=^https://.*\.vercel\.app$
CORS_ALLOWED_ORIGIN_REGEXES = env_list("CORS_ALLOWED_ORIGIN_REGEXES")

# Фронт робить лише GET із заголовком Accept.
CORS_ALLOW_METHODS = ["GET", "HEAD", "OPTIONS"]
CORS_ALLOW_HEADERS = ["accept", "content-type"]
CORS_ALLOW_CREDENTIALS = False
CORS_PREFLIGHT_MAX_AGE = 86400


# --- Логування -----------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{levelname}] {asctime} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": env_str("DJANGO_LOG_LEVEL", "INFO")},
}


def require_env(name: str) -> str:
    """Значення, без якого прод не має стартувати."""
    value = env_str(name)
    if not value:
        raise ImproperlyConfigured(f"Змінна оточення {name} обов'язкова у продакшні.")
    return value
