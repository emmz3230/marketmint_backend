import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(dotenv_path=BASE_DIR / '.env', override=False)

def env_value(name, default=''):
    value = os.getenv(name, default)
    return value.strip() if value else default

# Gemini AI – set GEMINI_API_KEY in your environment or .env file
GEMINI_API_KEY = env_value('GEMINI_API_KEY')

# Paystack settings
PAYSTACK_SECRET_KEY = env_value('PAYSTACK_SECRET_KEY')
if PAYSTACK_SECRET_KEY and not (
    PAYSTACK_SECRET_KEY.startswith('sk_test_')
    or PAYSTACK_SECRET_KEY.startswith('sk_live_')
):
    PAYSTACK_SECRET_KEY = ''
PAYSTACK_PUBLIC_KEY = env_value('PAYSTACK_PUBLIC_KEY')

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure--gce5289$6v#g*)cquis-mx9gti8fly2n3s9tk3-bpw)4-pyet')

DEBUG = os.getenv('DEBUG', 'True') == 'True'
# DEBUG = True


SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    raise RuntimeError('SECRET_KEY environment variable is required')

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
    if host.strip()
]
ALLOWED_HOSTS.append('marketmint-backend-1r51.onrender.com')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # 3rd party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',

    # Local apps
    'accounts.apps.AccountsConfig',
    'vendors.apps.VendorsConfig',
    'categories.apps.CategoriesConfig',
    'products.apps.ProductsConfig',
    'cart.apps.CartConfig',
    'orders.apps.OrdersConfig',
    'payments.apps.PaymentsConfig',
    'reviews.apps.ReviewsConfig',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

]

ROOT_URLCONF = 'ecommerce.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ecommerce.wsgi.application'

DATABASE_URL = env_value('DATABASE_URL')

if not DATABASE_URL:
    raise RuntimeError('DATABASE_URL environment variable is required for PostgreSQL')

DATABASE_CONFIG = dj_database_url.parse(
    DATABASE_URL,
    conn_max_age=600,
    conn_health_checks=True,
)
if DATABASE_CONFIG['ENGINE'] != 'django.db.backends.postgresql':
    raise RuntimeError('DATABASE_URL must use a PostgreSQL database')

DATABASES = {'default': DATABASE_CONFIG}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'static'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'accounts.CustomUser'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'AUTH_HEADER_TYPES': ('Bearer',),
}

CORS_ALLOW_ALL_ORIGINS = True

CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
    "x-session-id",
]

EMAIL_BACKEND = env_value(
    'EMAIL_BACKEND',
    'django.core.mail.backends.console.EmailBackend',
)
EMAIL_HOST = env_value('EMAIL_HOST')
EMAIL_PORT = int(env_value('EMAIL_PORT', '587'))
EMAIL_HOST_USER = env_value('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = env_value('EMAIL_HOST_PASSWORD')
EMAIL_USE_TLS = env_value('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_USE_SSL = env_value('EMAIL_USE_SSL', 'False').lower() == 'true'
DEFAULT_FROM_EMAIL = env_value('DEFAULT_FROM_EMAIL', 'Marketmint <noreply@marketmint.local>')
PASSWORD_RESET_URL = env_value(
    'PASSWORD_RESET_URL',
    'http://localhost:8080/reset-password',
)
