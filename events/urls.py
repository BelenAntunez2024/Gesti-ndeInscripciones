"""
Configuración de rutas (URLs) para la aplicación 'events'.

Este archivo define los patrones de URL que la aplicación de eventos reconoce y procesa,
asociando cada ruta con su respectiva vista.
"""

from django.urls import path
from . import views

urlpatterns = [
    # ------------------ SECCIÓN DE EVENTOS ------------------
    
    # Ruta raíz de la app (/). Muestra el listado de eventos deportivos.
    # views.EventListView.as_view() ejecuta el ciclo de vida de la vista basada en clase.
    # name='event_list' nos permite hacer enlaces reversos (ej: redirect('event_list')).
    path('', views.EventListView.as_view(), name='event_list'),
    
    # Detalle de un evento deportivo específico.
    # '<int:pk>' es un parámetro variable en la URL que captura el ID entero del evento
    # y se lo envía a la vista como 'pk' (Primary Key).
    path('events/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
    
    # Endpoint de acción POST para inscribir al usuario autenticado en un evento.
    path('events/<int:pk>/register/', views.RegisterToEventView.as_view(), name='register_to_event'),
    
    # Endpoint de acción POST para cancelar la inscripción activa del usuario en un evento.
    path('events/<int:pk>/cancel/', views.CancelRegistrationView.as_view(), name='cancel_registration'),
    
    
    # ------------------ SECCIÓN DE AUTENTICACIÓN Y PERFIL ------------------
    
    # Formulario de registro de nuevos usuarios en ArenaHub.
    path('register/', views.RegisterView.as_view(), name='register'),
    
    # Formulario de inicio de sesión.
    path('login/', views.CustomLoginView.as_view(), name='login'),
    
    # Cierre de sesión seguro.
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    
    # Panel de control privado (Dashboard) del usuario autenticado.
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
]
