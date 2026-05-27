from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    """
    Modelo de Usuario Personalizado.
    Heredamos de 'AbstractUser' de Django. Esto es una excelente práctica porque
    nos provee de toda la lógica de autenticación ya construida (registro, contraseñas
    encriptadas, permisos, inicio de sesión) pero nos da la flexibilidad de agregar
    campos específicos de nuestro negocio desde el principio sin romper la base de datos.
    """
    dni = models.CharField(
        max_length=20,
        unique=True,                         # Obliga a que no existan dos usuarios con el mismo DNI en la BD.
        verbose_name="DNI",                  # Nombre legible que se mostrará en formularios y admin.
        help_text="Documento Nacional de Identidad sin puntos ni guiones"
    )
    birth_date = models.DateField(
        null=True,                           # Permite guardar valores vacíos a nivel de base de datos.
        blank=True,                          # Permite que el campo no sea obligatorio en formularios de la UI.
        verbose_name="Fecha de nacimiento"
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        # Representación en cadena de texto del usuario (facilita su lectura en el admin).
        return f"{self.username} - {self.dni}"


class Event(models.Model):
    """
    Modelo para los Eventos Deportivos.
    Representa un torneo, carrera o actividad deportiva disponible para inscripción.
    """
    title = models.CharField(max_length=200, verbose_name="Título")
    description = models.TextField(verbose_name="Descripción")
    date = models.DateTimeField(verbose_name="Fecha y Hora")
    location = models.CharField(max_length=255, verbose_name="Ubicación")
    max_capacity = models.PositiveIntegerField(verbose_name="Capacidad Máxima")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="Precio"
    )
    image = models.ImageField(
        upload_to='events/',                 # Carpeta de destino dentro de MEDIA_ROOT.
        null=True,                           # Opcional en BD.
        blank=True,                          # Opcional en formularios.
        verbose_name="Imagen del Evento"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,                   # Django guarda automáticamente la fecha y hora de creación de la fila.
        verbose_name="Creado el"
    )

    class Meta:
        ordering = ['date']                  # Ordena los eventos por fecha por defecto.
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"

    def __str__(self):
        return self.title

    def active_registrations_count(self):
        """
        Retorna la cantidad de usuarios actualmente inscritos de forma activa.
        Utiliza 'related_name' de la relación para filtrar inscripciones activas ('registered').
        """
        return self.registrations.filter(status='registered').count()

    def available_spots(self):
        """
        Calcula y retorna la cantidad de cupos disponibles libres.
        Evita números negativos limitando el valor mínimo a 0.
        """
        return max(0, self.max_capacity - self.active_registrations_count())

    def occupancy_percentage(self):
        """
        Calcula el porcentaje de cupos ocupados sobre el total.
        Es sumamente útil para alimentar dinámicamente barras de progreso en el front-end.
        """
        if self.max_capacity > 0:
            pct = (self.active_registrations_count() / self.max_capacity) * 100
            return min(100, int(pct)) # Limita el porcentaje máximo a 100%
        return 0

    def is_full(self):
        """
        Retorna True si no quedan cupos disponibles para el evento.
        """
        return self.available_spots() <= 0


class Registration(models.Model):
    """
    Modelo de relación intermedia 'Inscripción'.
    Asocia un Usuario (User) con un Evento (Event), representando su inscripción.
    """
    STATUS_CHOICES = [
        ('registered', 'Inscrito'),
        ('cancelled', 'Cancelado'),
    ]

    # ForeignKey establece una relación de muchos a uno.
    # on_delete=models.CASCADE indica que si se elimina un usuario, se eliminan sus inscripciones asociadas.
    # related_name='registrations' permite acceder a las inscripciones desde el usuario (user.registrations).
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name="Usuario"
    )
    
    # related_name='registrations' permite acceder a las inscripciones desde el evento (event.registrations).
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name="Evento"
    )
    
    registration_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Inscripción"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='registered',
        verbose_name="Estado"
    )

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        
        # constraints permite definir restricciones complejas en la base de datos.
        # UniqueConstraint en 'user' y 'event' garantiza que un usuario no pueda registrarse
        # más de una vez en el mismo evento a nivel de base de datos.
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'event'],
                name='unique_user_event_registration'
            )
        ]

    def __str__(self):
        return f"{self.user.username} -> {self.event.title} ({self.get_status_display()})"
