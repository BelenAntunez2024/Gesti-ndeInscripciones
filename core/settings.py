"""
Configuración de Django para el proyecto ArenaHub.

Este archivo contiene todos los ajustes y parámetros de configuración del proyecto.
Se ha documentado detalladamente cada sección para facilitar su aprendizaje y comprensión.
"""

import os
from pathlib import Path

# BASE_DIR define la ruta raíz del proyecto en el disco.
# __file__ es la ruta de este archivo (settings.py). 
# .resolve().parent.parent sube dos niveles para llegar a la carpeta 'arenahub'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECRET_KEY es una clave secreta utilizada para proporcionar firmas criptográficas.
# Es vital para la seguridad en producción (evita la falsificación de sesiones y cookies).
# Intentamos leerla de las variables de entorno, si no existe usamos una por defecto para desarrollo.
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-development-key-arenahub-2026')

# DEBUG activa o desactiva el modo de depuración.
# En desarrollo (True) muestra páginas detalladas de error con el código y traza de error.
# En producción SIEMPRE debe ser False para no exponer detalles internos del servidor.
DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# ALLOWED_HOSTS define qué nombres de dominio o IPs pueden acceder a esta app.
# '*' permite cualquier dominio (ideal para desarrollo y Docker local).
ALLOWED_HOSTS = ['*']

# INSTALLED_APPS registra todas las aplicaciones de Django activas en este proyecto.
# Django viene con varias aplicaciones integradas por defecto (contrib.admin, contrib.auth, etc.).
INSTALLED_APPS = [
    'django.contrib.admin',         # El panel de administración autogenerado de Django.
    'django.contrib.auth',          # El sistema de autenticación (usuarios, grupos, permisos).
    'django.contrib.contenttypes',  # Permite asociar permisos y comportamientos a modelos específicos.
    'django.contrib.sessions',      # Controla las sesiones de usuario en el navegador (cookies).
    'django.contrib.messages',      # Permite enviar notificaciones temporales (éxito, error) al usuario.
    'django.contrib.staticfiles',   # Administra archivos CSS, JavaScript e imágenes estáticas del tema visual.
    
    # Aplicaciones propias del proyecto:
    'events.apps.EventsConfig',     # Registra la app 'events' usando su clase de configuración oficial.
]

# MIDDLEWARE es una estructura de control que procesa las peticiones (requests) y respuestas (responses).
# Cada elemento realiza una tarea de seguridad, sesión o procesamiento intermedio de forma secuencial.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',             # Aplica mejoras de seguridad en las cabeceras HTTP.
    'django.contrib.sessions.middleware.SessionMiddleware',       # Gestiona las sesiones entre peticiones del navegador.
    'django.middleware.common.CommonMiddleware',                 # Maneja redirecciones y urls (por ejemplo, agregar o quitar la barra diagonal final).
    'django.middleware.csrf.CsrfViewMiddleware',                 # Protege los formularios contra ataques de Falsificación de Petición en Sitios Cruzados (CSRF).
    'django.contrib.auth.middleware.AuthenticationMiddleware',   # Asocia el usuario autenticado a la petición mediante 'request.user'.
    'django.contrib.messages.middleware.MessageMiddleware',       # Permite gestionar y mostrar mensajes temporales al usuario.
    'django.middleware.clickjacking.XFrameOptionsMiddleware',     # Protege la app de ser renderizada dentro de frames en páginas externas (evita Clickjacking).
]

# ROOT_URLCONF indica a Django dónde se encuentra el archivo de enrutamiento URL principal.
ROOT_URLCONF = 'core.urls'

# TEMPLATES configura el motor de renderizado HTML de Django y dónde buscar las plantillas visuales.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates', # Motor de plantillas por defecto de Django.
        'DIRS': [BASE_DIR / 'templates'],                             # Directorio global para plantillas comunes (opcional).
        'APP_DIRS': True,                                             # Indica a Django que busque plantillas dentro del directorio 'templates/' de cada app.
        'OPTIONS': {
            'context_processors': [
                # Context processors inyectan variables globales automáticamente en todas las plantillas.
                'django.template.context_processors.debug',           # Inyecta información de depuración si debug está activo.
                'django.template.context_processors.request',         # Hace disponible el objeto 'request' en el HTML.
                'django.contrib.auth.context_processors.auth',       # Hace disponible el objeto 'user' en el HTML.
                'django.contrib.messages.context_processors.messages',# Hace disponible la lista de notificaciones 'messages' en el HTML.
            ],
        },
    },
]

# Configuración del servidor de aplicación WSGI y ASGI.
WSGI_APPLICATION = 'core.wsgi.application'
ASGI_APPLICATION = 'core.asgi.application'

# DATABASES define la conexión a la base de datos.
# Por simplicidad y portabilidad, configuramos SQLite como motor local.
# Se creará un archivo 'db.sqlite3' en la raíz del proyecto.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# AUTH_USER_MODEL redefine el modelo de usuario que usará Django en todo el sistema.
# Le indicamos que apunte a nuestro modelo 'User' personalizado dentro de la app 'events'.
AUTH_USER_MODEL = 'events.User'

# AUTH_PASSWORD_VALIDATORS valida que las contraseñas de los usuarios cumplan con requisitos mínimos de seguridad.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator', # Evita contraseñas similares a los datos del usuario.
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',           # Valida longitud mínima.
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',          # Evita contraseñas comunes (ej. 'password123').
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',         # Evita contraseñas que contengan únicamente números.
    },
]

# Configuración de Internacionalización (Idioma y Zona Horaria).
# Idioma español de Argentina (es-ar) y huso horario de Argentina.
LANGUAGE_CODE = 'es-ar'
TIME_ZONE = 'America/Argentina/Buenos_Aires'
USE_I18N = True # Habilita el sistema de traducción de Django.
USE_TZ = True   # Almacena las fechas/horas en formato UTC en la BD y las convierte a la zona horaria local al renderizar.

# Configuración de Archivos Estáticos (CSS, JavaScript, Imágenes de diseño).
# STATIC_URL es la URL pública con la que el navegador web solicitará estos archivos.
STATIC_URL = '/static/'

# STATICFILES_DIRS indica a Django directorios adicionales fuera de las apps donde buscar archivos estáticos.
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# STATIC_ROOT es la ruta absoluta en disco donde se recopilarán todos los archivos estáticos en producción al correr 'collectstatic'.
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Configuración de Archivos Multimedia (Imágenes y Archivos subidos por los usuarios).
# MEDIA_URL es la URL pública para acceder a los archivos subidos (ej: /media/events/carrera.jpg).
MEDIA_URL = '/media/'

# MEDIA_ROOT es la carpeta en el servidor donde se guardarán físicamente los archivos subidos.
MEDIA_ROOT = BASE_DIR / 'media'

# Configuración y comportamiento de la autenticación de usuarios.
# LOGIN_URL: Ruta a la que se redirige al usuario si intenta acceder a una vista privada sin loguearse.
LOGIN_URL = 'login'

# LOGIN_REDIRECT_URL: Ruta por defecto a la que se redirige al usuario tras iniciar sesión exitosamente.
LOGIN_REDIRECT_URL = 'event_list'

# LOGOUT_REDIRECT_URL: Ruta a la que se redirige al usuario tras cerrar sesión.
LOGOUT_REDIRECT_URL = 'event_list'

# DEFAULT_AUTO_FIELD define el tipo de clave primaria autogenerada por defecto para nuevos modelos.
# BigAutoField usa enteros grandes de 64 bits para prevenir quedarse sin IDs.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
