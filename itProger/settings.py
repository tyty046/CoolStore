from pathlib import Path
import os
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_URL = '/media/'                     # URL, по которому будут доступны файлы
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')  # папка на диске, где хранятся файлы
# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-%l(w)j2hh17)xo7ja7l+a=f#m6-dg_l_6=0pt)-55dz$ecu)%k'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True # показывает ошибки на сайте, когда будет в общем доступе поставить на False!

ALLOWED_HOSTS = [] #ip сервера на котором надо будет выгрузить сайт!


# Application definition

INSTALLED_APPS = [ # хранить новые приложения
    "unfold",
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'blog',
    'goods'
]

UNFOLD = {
    "SITE_TITLE": "Кулстор — Администрирование",
    "SITE_HEADER": "Кулстор",
    "SITE_SUBHEADER": "Управление интернет-магазином",
    "SITE_ICON": "/static/admin/icon.png",          # путь к иконке 32x32
    "SITE_LOGO": "/static/admin/logo_light.png",   # светлый логотип (на тёмном фоне)
    "SITE_URL": "/",
    "THEME": "dark",                                # тёмная тема по умолчанию
    "COLORS": {
        "primary": {
            "500": "46 204 113", # Основной зелёный (--accent)
            "600": "39 174 96",  # Тёмно-зелёный (--accent-hover)
        },
        "base": {
            "900": "3 7 18",     # Очень тёмный фон
            "800": "17 24 39",   # Фон карточек
        },
    },

    "BORDER_RADIUS": "12px",
    "TABS": [
        {
            "models": ["goods.Category", "goods.Goods"],
            "items": [
                {
                    "title": "Категории",
                    "icon": "folder",
                    "link": "/admin/goods/category/",
                },
                {
                    "title": "Товары",
                    "icon": "inventory",
                    "link": "/admin/goods/goods/",
                },
            ],
        },
    ],
"SIDEBAR": {
            "navigation": [
                {
                    "title": "Управление каталогом",
                    "icon": "inventory",
                    "items": [                     # ← ключ items обязателен!
                        {"title": "Категории", "link": "/admin/goods/category/"},
                        {"title": "Товары", "link": "/admin/goods/goods/"},
                    ],
                },
                {
                    "title": "Пользователи",
                    "icon": "group",
                    "items": [
                        {"title": "Пользователи", "link": "/admin/auth/user/"},
                        {"title": "Группы", "link": "/admin/auth/group/"},
                    ],
                },
            ],
        },
    "STYLES": [
        "/static/admin/custom_admin.css",
        lambda request: "https://fonts.googleapis.com/css2?family=Tektur:wght@400;500;600;700;800;900&display=swap",# дополнительные стили (шрифты, тени)
    ],
"FONTS": {
        "sans": ["Tektur", "ui-sans-serif", "system-ui"],
    },
    "ENVIRONMENT": "prod",
    "ENVIRONMENT_COLOR": "#1e88e5",
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'itProger.urls'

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

WSGI_APPLICATION = 'itProger.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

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


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]