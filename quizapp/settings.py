"""
Django settings for quizapp project.
"""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent



SECRET_KEY = 'django-insecure-2i-%53x9vf!8rccy6y-_8&ahbr0@7xef286a55&s3w%j*j6vvt'
DEBUG = True
ALLOWED_HOSTS = []


INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    "widget_tweaks",
    

]


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'quizapp.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],   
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

WSGI_APPLICATION = 'quizapp.wsgi.application'


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True



STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]   # ✅ add this
STATIC_ROOT = BASE_DIR / "staticfiles"     # for collectstatic



DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


AUTH_USER_MODEL = 'accounts.CustomUser'
AUTHENTICATION_BACKENDS = [
    'accounts.backends.EmailBackend',
    'django.contrib.auth.backends.ModelBackend',
]


MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / "media"

JAZZMIN_SETTINGS = {
    "site_title": "Quiz Admin",
    "site_header": "Admin",
    "site_brand": "Quiz",
    "welcome_sign": "Welcome to the Quiz Admin Panel",
    "copyright": "infosys",
    "search_model": ["auth.User"],

    "usermenu_links": [
        {"model": "auth.user"}
    ],
    "use_google_fonts_cdn": True,

    "site_logo_classes": "img-circle",
    "site_logo": "images/quiz.png",         # Logo for the site header
    "login_logo": "images/quiz.png",        # Logo for the login page
    "login_logo_dark": "images/quiz.png",   # Logo for the login page (dark mode)
    "custom_css": "admin/css/custom.css",   # Optional custom CSS
    
    "user_avatar": "avatar_url",

    "icons": {
        "accounts.CustomUser": "fas fa-user-circle",
        "accounts.Category": "fas fa-book",
        "accounts.SubCategory": "fas fa-layer-group",
        "accounts.Quiz": "fas fa-question-circle",
        "accounts.Question": "fas fa-lightbulb",
        "accounts.QuizHistory": "fas fa-history",
        "accounts.UserAnswer": "fas fa-check",
    },
}

JAZZMIN_UI_TWEAKS = {
    "theme": "cerulean",
}