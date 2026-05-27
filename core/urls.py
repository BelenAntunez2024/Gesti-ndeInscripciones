"""
Configuración de URL principal del proyecto ArenaHub.

Este archivo define el enrutamiento general del proyecto. Asocia rutas específicas
a controladores o incluye las rutas de otras aplicaciones.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# urlpatterns es una lista de rutas que Django evalúa secuencialmente.
urlpatterns = [
    # Ruta para el panel de administración (/admin/)
    path('admin/', admin.site.urls),
    
    # Ruta raíz (/). Redirige todo el tráfico que no coincida con 'admin/'
    # hacia el archivo de rutas propio de la aplicación 'events' (events/urls.py).
    path('', include('events.urls')),
]

# Durante el desarrollo (cuando DEBUG = True en settings.py), Django no sirve de manera
# automática los archivos subidos por el usuario (archivos multimedia/media).
# Por lo tanto, concatenamos manualmente una ruta para que Django sirva estas imágenes
# directamente desde la carpeta definida en MEDIA_ROOT mediante la URL en MEDIA_URL.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
