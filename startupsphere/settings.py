import importlib.util
import os
import ssl
import warnings
from pathlib import Path
from dotenv import load_dotenv

HAS_WHITENOISE = importlib.util.find_spec("whitenoise") is not None

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / '.env')

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

SECRET_KEY = os.getenv("SECRET_KEY", "")

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-local-dev-only-change-in-production"
    else:
        from django.core.exceptions import ImproperlyConfigured
        raise ImproperlyConfigured("SECRET_KEY environment variable must be set when DEBUG=False.")
elif not DEBUG and (len(SECRET_KEY) < 32 or SECRET_KEY.startswith("django-insecure-")):
    from django.core.exceptions import ImproperlyConfigured
    raise ImproperlyConfigured("SECRET_KEY must be a strong random string (>=32 chars) when DEBUG=False.")

DEFAULT_ALLOWED_HOSTS = "127.0.0.1,localhost"
ALLOWED_HOSTS = [
    host.strip() for host in os.getenv("ALLOWED_HOSTS", DEFAULT_ALLOWED_HOSTS).split(",") if host.strip()
]
if not DEBUG and "*" in ALLOWED_HOSTS:
    from django.core.exceptions import ImproperlyConfigured
    raise ImproperlyConfigured("Wildcard '*' in ALLOWED_HOSTS is forbidden when DEBUG=False.")

_vercel_url = os.getenv("VERCEL_URL", "").strip()
if _vercel_url and _vercel_url not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_vercel_url)

_space_host = os.getenv("SPACE_HOST", "").strip()
ON_HF_SPACES = bool(_space_host or os.getenv("SPACE_ID", "").strip())
if _space_host and _space_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_space_host)

_render_host = os.getenv("RENDER_EXTERNAL_HOSTNAME", "").strip()
if _render_host and _render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_render_host)

# Ensure container health checks on loopback never fail with 400 DisallowedHost
if ON_HF_SPACES or _render_host:
    for _local_host in ("127.0.0.1", "localhost"):
        if _local_host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(_local_host)

# Number of trusted reverse proxies appending to X-Forwarded-For (1 on HF Spaces / Railway)
TRUSTED_PROXY_COUNT = max(1, int(os.getenv("TRUSTED_PROXY_COUNT", "1")))

# Admin panel hardening (set ADMIN_ENABLED=False to disable /admin/ entirely in prod,
# set ADMIN_URL to a random secret path, and set ADMIN_ALLOWED_USERNAME to lock access to one owner).
ADMIN_ENABLED = os.getenv("ADMIN_ENABLED", "True").lower() == "true"
ADMIN_URL = os.getenv("ADMIN_URL", "admin/").strip().lstrip("/")
if ADMIN_URL and not ADMIN_URL.endswith("/"):
    ADMIN_URL += "/"
ADMIN_ALLOWED_USERNAME = os.getenv("ADMIN_ALLOWED_USERNAME", "").strip()
ADMIN_ONLY_SUPERUSER = os.getenv("ADMIN_ONLY_SUPERUSER", "True").lower() == "true"

DEFAULT_CSRF_TRUSTED_ORIGINS = ""
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CSRF_TRUSTED_ORIGINS", DEFAULT_CSRF_TRUSTED_ORIGINS).split(",")
    if origin.strip()
]
if _vercel_url:
    _vercel_origin = f"https://{_vercel_url}"
    if _vercel_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_vercel_origin)
if _space_host:
    _space_origin = f"https://{_space_host}"
    if _space_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_space_origin)
if _render_host:
    _render_origin = f"https://{_render_host}"
    if _render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_render_origin)

# Optional canonical base URL for password reset links (prevents Host header poisoning)
SITE_URL = os.getenv("SITE_URL", "").rstrip("/")

# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    
    # Custom Apps
    "accounts",
    "startup",
    "analysis",
    "reports",
    "dashboard",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "startupsphere.middleware.SecurityHeadersMiddleware",
    *(["whitenoise.middleware.WhiteNoiseMiddleware"] if HAS_WHITENOISE else []),
    # Catch DB connection failures after SecurityMiddleware so security headers still apply
    "startupsphere.middleware.DatabaseConnectionMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "startupsphere.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "startupsphere.wsgi.application"

# Database (MySQL only)
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases
DB_NAME = os.getenv("DB_NAME", "startupsphere")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")

DB_OPTIONS = {
    "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
    "charset": "utf8mb4",
    "connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "10")),
}
# TLS/SSL support for managed MySQL hosts (e.g. TiDB Cloud Serverless, Aiven)
# Note: PyMySQL ignores `ssl_mode` and silently disables cert verification unless
# `ca` (or `verify_mode`) is explicitly passed.
_db_ssl_ca = os.getenv("DB_SSL_CA", "").strip()
_db_ssl_enabled = os.getenv("DB_SSL", "False").lower() == "true"
_db_ssl_verify = os.getenv("DB_SSL_VERIFY", "True").lower() == "true"
if _db_ssl_ca:
    DB_OPTIONS["ssl"] = {
        "ca": _db_ssl_ca,
        "check_hostname": _db_ssl_verify,
        "verify_mode": ssl.CERT_REQUIRED if _db_ssl_verify else ssl.CERT_NONE,
    }
elif _db_ssl_enabled:
    _default_ca = None
    try:
        import certifi
        _default_ca = certifi.where()
    except Exception:
        pass
    if not _default_ca and os.path.exists("/etc/ssl/certs/ca-certificates.crt"):
        _default_ca = "/etc/ssl/certs/ca-certificates.crt"

    if _db_ssl_verify and _default_ca:
        DB_OPTIONS["ssl"] = {
            "ca": _default_ca,
            "check_hostname": True,
            "verify_mode": ssl.CERT_REQUIRED,
        }
    elif _db_ssl_verify:
        warnings.warn(
            "DB_SSL=True but no CA bundle found; set DB_SSL_CA or install certifi to verify MySQL TLS.",
            RuntimeWarning,
        )
        DB_OPTIONS["ssl"] = {"check_hostname": True, "verify_mode": ssl.CERT_REQUIRED}
    else:
        DB_OPTIONS["ssl"] = {"check_hostname": False, "verify_mode": ssl.CERT_NONE}

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": DB_NAME,
        "USER": DB_USER,
        "PASSWORD": DB_PASSWORD,
        "HOST": DB_HOST,
        "PORT": DB_PORT,
        "CONN_MAX_AGE": int(os.getenv("DB_CONN_MAX_AGE", "0")),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": DB_OPTIONS,
    }
}

# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedStaticFilesStorage"
            if HAS_WHITENOISE
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Cap request body sizes to mitigate memory-exhaustion DoS
DATA_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv("DATA_UPLOAD_MAX_MEMORY_SIZE", str(2 * 1024 * 1024)))
FILE_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv("FILE_UPLOAD_MAX_MEMORY_SIZE", str(1 * 1024 * 1024)))
DATA_UPLOAD_MAX_NUMBER_FIELDS = int(os.getenv("DATA_UPLOAD_MAX_NUMBER_FIELDS", "100"))

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Authentication links configuration
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "dashboard:index"
LOGOUT_REDIRECT_URL = "core:landing"

# Bootstrap message settings for django messages mapping
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG: 'secondary',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}

# Separate in-process caches so rate-limit floods cannot evict active validation jobs
# or Gemini API key cooldown circuit breakers.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "startupsphere-default",
        "TIMEOUT": 3600,
        "OPTIONS": {"MAX_ENTRIES": 5000},
    },
    "ratelimit": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "startupsphere-ratelimit",
        "TIMEOUT": 3600,
        "OPTIONS": {"MAX_ENTRIES": 10000},
    },
}

# AI / NLP Settings
# Hybrid mode: local multi-library NLP (spaCy, NLTK, scikit-learn, Gensim, YAKE, Sentence Transformers)
# ALWAYS runs first for scoring, classification, entities, sentiment, keywords, topics, and similarity.
# Gemini enriches only the open-ended generative/strategic fields (competitors, MVP steps, tech stack,
# SWOT, market sizing, roadmap, regulatory risks, pitches, etc.) grounded in those NLP outputs.
def _load_gemini_api_keys():
    """Loads Gemini keys from GEMINI_API_KEY1..GEMINI_API_KEY9, GEMINI_API_KEY, and GEMINI_API_KEYS."""
    candidates = []
    for idx in range(1, 10):
        candidates.append(os.getenv(f"GEMINI_API_KEY{idx}", "").strip())
    candidates.append(os.getenv("GEMINI_API_KEY", "").strip())
    for item in os.getenv("GEMINI_API_KEYS", "").split(","):
        candidates.append(item.strip())

    seen = set()
    keys = []
    for key in candidates:
        if key and key not in seen:
            seen.add(key)
            keys.append(key)
    return keys


USE_GEMINI_ENRICHMENT = os.getenv("USE_GEMINI_ENRICHMENT", "True").lower() == "true"
GEMINI_API_KEYS = _load_gemini_api_keys()
GEMINI_API_KEY = GEMINI_API_KEYS[0] if GEMINI_API_KEYS else ""
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
# Default False so free-tier keys do not waste a separate 429-prone Search Grounding call on every run.
USE_GOOGLE_SEARCH_GROUNDING = os.getenv("USE_GOOGLE_SEARCH_GROUNDING", "False").lower() == "true"
REQUIRE_SEARCH_FOR_GO = os.getenv("REQUIRE_SEARCH_FOR_GO", "False").lower() == "true"
GEMINI_TIMEOUT_MS = int(os.getenv("GEMINI_TIMEOUT_MS", "20000"))
GEMINI_GROUNDING_COOLDOWN_SECONDS = int(os.getenv("GEMINI_GROUNDING_COOLDOWN_SECONDS", "3600"))
GEMINI_KEY_COOLDOWN_SECONDS = int(os.getenv("GEMINI_KEY_COOLDOWN_SECONDS", "120"))
GEMINI_AUTH_COOLDOWN_SECONDS = int(os.getenv("GEMINI_AUTH_COOLDOWN_SECONDS", "3600"))
NLP_PREWARM_ON_STARTUP = os.getenv("NLP_PREWARM_ON_STARTUP", "True").lower() == "true"

# Configurable Rate Limits & Concurrency Guards (env-overridable)
MAX_SUBMISSIONS_PER_HOUR = int(os.getenv("MAX_SUBMISSIONS_PER_HOUR", "10"))
MAX_CONCURRENT_VALIDATIONS = max(1, int(os.getenv("MAX_CONCURRENT_VALIDATIONS", "2")))
GLOBAL_GEMINI_CALLS_PER_HOUR = max(1, int(os.getenv("GLOBAL_GEMINI_CALLS_PER_HOUR", "60")))
RATE_LIMIT_REGISTER = int(os.getenv("RATE_LIMIT_REGISTER", "10"))
RATE_LIMIT_LOGIN = int(os.getenv("RATE_LIMIT_LOGIN", "15"))
RATE_LIMIT_LOGIN_USER = int(os.getenv("RATE_LIMIT_LOGIN_USER", "10"))
RATE_LIMIT_ADMIN_LOGIN = int(os.getenv("RATE_LIMIT_ADMIN_LOGIN", "5"))
RATE_LIMIT_FORGOT_PW = int(os.getenv("RATE_LIMIT_FORGOT_PW", "5"))
RATE_LIMIT_FORGOT_PW_EMAIL = int(os.getenv("RATE_LIMIT_FORGOT_PW_EMAIL", "3"))
RATE_LIMIT_CHANGE_PW = int(os.getenv("RATE_LIMIT_CHANGE_PW", "10"))
RATE_LIMIT_PDF = int(os.getenv("RATE_LIMIT_PDF", "20"))

# Email configuration (console backend by default in development)
EMAIL_BACKEND = os.getenv(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False").lower() == "true"
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    from django.core.exceptions import ImproperlyConfigured
    raise ImproperlyConfigured("EMAIL_USE_TLS and EMAIL_USE_SSL are mutually exclusive.")
EMAIL_TIMEOUT = int(os.getenv("EMAIL_TIMEOUT", "10"))
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "noreply@startupsphere.local")
if not DEBUG and EMAIL_BACKEND.endswith("smtp.EmailBackend") and not EMAIL_HOST:
    warnings.warn(
        "EMAIL_HOST is not set while DEBUG=False; password reset emails will fail to send.",
        RuntimeWarning,
    )

# Structured console logging so HF Spaces / container logs capture errors & security events
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {
            "format": "[{asctime}] {levelname} {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": os.getenv("LOG_LEVEL", "INFO"),
    },
    "loggers": {
        "django.security": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
        "gensim": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}

# Cookie hardening (all forms use {% csrf_token %} hidden inputs; JS never needs cookies)
# Opt into partitioned SameSite=None cookies on HF Spaces only when HF_EMBED_COOKIES=True
# so login works inside the huggingface.co Space iframe while staying partitioned (CHIPS).
HF_EMBED_COOKIES = (
    ON_HF_SPACES
    and not DEBUG
    and os.getenv("HF_EMBED_COOKIES", "False").lower() == "true"
)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "None" if HF_EMBED_COOKIES else "Lax"
SESSION_COOKIE_AGE = int(os.getenv("SESSION_COOKIE_AGE", str(60 * 60 * 24 * 7)))
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "None" if HF_EMBED_COOKIES else "Lax"

# Reverse proxy awareness (required on Vercel / Railway so HTTPS doesn't cause redirect loops)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Production security hardening (active only when DEBUG=False)
if not DEBUG:
    SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True").lower() == "true"
    SECURE_REDIRECT_EXEMPT = [r"^healthz/?$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = os.getenv("SECURE_HSTS_PRELOAD", "False").lower() == "true"
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    # On Hugging Face Spaces, CSP frame-ancestors handles allowed iframe embedding
    X_FRAME_OPTIONS = "SAMEORIGIN" if ON_HF_SPACES else "DENY"
