from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, Event, Registration

class UserAdmin(BaseUserAdmin):
    """
    Personalización de la administración del Modelo de Usuario.
    Heredamos de 'BaseUserAdmin' para conservar todas las funciones de seguridad de contraseñas de Django
    pero integramos los nuevos campos 'dni' y 'birth_date'.
    """
    # Columnas que se mostrarán en la lista general de usuarios.
    list_display = ('username', 'email', 'dni', 'birth_date', 'is_staff', 'is_active')
    
    # Filtros laterales en el panel de administración.
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    
    # Buscador para encontrar usuarios rápidamente.
    search_fields = ('username', 'email', 'dni')
    
    ordering = ('username',)
    
    # fieldsets organiza la visualización de los datos del usuario en grupos dentro del formulario de edición.
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Información Adicional (ArenaHub)', {'fields': ('dni', 'birth_date')}),
    )
    
    # add_fieldsets define los campos visibles al dar de alta un usuario directamente desde el admin.
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Información Adicional (ArenaHub)', {
            'classes': ('wide',),
            'fields': ('email', 'dni', 'birth_date'),
        }),
    )


class EventAdmin(admin.ModelAdmin):
    """
    Personalización de la administración de Eventos.
    Enriquece la visualización de los eventos con métricas de cupos y ocupación.
    """
    # Columnas en el listado de eventos (incluimos métodos calculados).
    list_display = (
        'title', 
        'date', 
        'location', 
        'max_capacity', 
        'get_active_registrations', 
        'get_available_spots', 
        'get_occupancy', 
        'price'
    )
    
    list_filter = ('date', 'location')
    search_fields = ('title', 'location', 'description')
    
    # Evita que se pueda modificar la fecha de creación en el panel de administración.
    readonly_fields = ('created_at',)
    
    # Métodos para mostrar información calculada en las columnas de la tabla.
    def get_active_registrations(self, obj):
        return obj.active_registrations_count()
    get_active_registrations.short_description = "Inscritos"

    def get_available_spots(self, obj):
        return obj.available_spots()
    get_available_spots.short_description = "Cupos Libres"

    def get_occupancy(self, obj):
        """
        Calcula la ocupación y retorna un tag HTML con formato dinámico de colores.
        Usa 'format_html' para escapar código malicioso pero permitiendo renderizado seguro de HTML.
        """
        pct = obj.occupancy_percentage()
        color = "#10b981"  # Color verde por defecto.
        if pct >= 100:
            color = "#ef4444"  # Rojo si la capacidad está al límite.
        elif pct >= 80:
            color = "#f59e0b"  # Naranja si está casi lleno.
            
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}%</span>', 
            color, 
            pct
        )
    get_occupancy.short_description = "Ocupación"


class RegistrationAdmin(admin.ModelAdmin):
    """
    Personalización de la administración de Inscripciones.
    Permite filtrar por evento, estado y buscar por datos del usuario relacionado.
    """
    list_display = ('user', 'event', 'registration_date', 'status')
    list_filter = ('status', 'registration_date', 'event')
    
    # El doble guión bajo '__' permite acceder a campos de modelos relacionados (ForeignKeys).
    # En este caso, buscaremos inscripciones por el username o DNI del usuario, y por el título del evento.
    search_fields = ('user__username', 'user__dni', 'event__title')
    
    # Permite cambiar el estado de la inscripción directamente desde la tabla sin entrar a editar la fila.
    list_editable = ('status',)


# Registramos los modelos asociados a sus clases administradoras correspondientes.
admin.site.register(User, UserAdmin)
admin.site.register(Event, EventAdmin)
admin.site.register(Registration, RegistrationAdmin)
