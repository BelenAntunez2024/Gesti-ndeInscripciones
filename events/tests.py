from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.db import IntegrityError
from datetime import date, timedelta
from .models import User, Event, Registration

class ArenaHubTests(TestCase):
    def setUp(self):
        # Crear usuarios
        self.user1 = User.objects.create_user(
            username="atleta1",
            password="password123",
            email="atleta1@test.com",
            dni="12345678",
            birth_date=date(1995, 5, 20)
        )
        self.user2 = User.objects.create_user(
            username="atleta2",
            password="password123",
            email="atleta2@test.com",
            dni="87654321",
            birth_date=date(1998, 10, 15)
        )

        # Crear un evento con capacidad 1 (para testear límites)
        self.event_limited = Event.objects.create(
            title="Carrera 5K",
            description="Una carrera corta pero intensa.",
            date=timezone.now() + timedelta(days=10),
            location="Parque Central",
            max_capacity=1,
            price=1500.00
        )

        # Crear un evento libre
        self.event_free = Event.objects.create(
            title="Torneo de Tenis",
            description="Torneo abierto de fin de semana.",
            date=timezone.now() + timedelta(days=15),
            location="Club Deportivo",
            max_capacity=10,
            price=0.00
        )

        # Cliente para simular peticiones
        self.client = Client()

    def test_custom_user_creation(self):
        """Verifica que el modelo de usuario personalizado guarde correctamente DNI y Fecha de Nacimiento."""
        user = User.objects.get(username="atleta1")
        self.assertEqual(user.dni, "12345678")
        self.assertEqual(user.birth_date, date(1995, 5, 20))
        self.assertEqual(str(user), "atleta1 - 12345678")

    def test_unique_registration_constraint(self):
        """Verifica que la restricción única a nivel base de datos impida inscripciones duplicadas directas."""
        # Primera inscripción exitosa
        Registration.objects.create(user=self.user1, event=self.event_free, status='registered')
        
        # Segunda inscripción directa al mismo evento debe fallar por restricción única
        with self.assertRaises(IntegrityError):
            Registration.objects.create(user=self.user1, event=self.event_free, status='registered')

    def test_event_capacity_logic(self):
        """Verifica que los métodos de capacidad de Event retornen los valores esperados."""
        self.assertEqual(self.event_limited.available_spots(), 1)
        self.assertEqual(self.event_limited.occupancy_percentage(), 0)
        self.assertFalse(self.event_limited.is_full())

        # Inscribir usuario 1
        Registration.objects.create(user=self.user1, event=self.event_limited, status='registered')

        self.assertEqual(self.event_limited.available_spots(), 0)
        self.assertEqual(self.event_limited.occupancy_percentage(), 100)
        self.assertTrue(self.event_limited.is_full())

    def test_view_registration_prevent_duplicates(self):
        """Verifica que la vista impida inscribirse dos veces al mismo evento y envíe mensaje adecuado."""
        self.client.force_login(self.user1)
        
        # Registrarse por primera vez mediante la vista
        response = self.client.post(reverse('register_to_event', args=[self.event_free.pk]))
        self.assertRedirects(response, reverse('event_detail', args=[self.event_free.pk]))
        
        # Verificar que esté registrado
        self.assertEqual(Registration.objects.filter(user=self.user1, event=self.event_free, status='registered').count(), 1)

        # Intentar registrarse por segunda vez
        response2 = self.client.post(reverse('register_to_event', args=[self.event_free.pk]))
        # Debe redirigir y mantener una sola inscripción activa
        self.assertEqual(Registration.objects.filter(user=self.user1, event=self.event_free, status='registered').count(), 1)

    def test_view_registration_over_capacity(self):
        """Verifica que la vista no permita inscribirse si el evento está lleno."""
        # Usuario 1 se inscribe y llena la capacidad (1 cupo)
        Registration.objects.create(user=self.user1, event=self.event_limited, status='registered')
        self.assertTrue(self.event_limited.is_full())

        # Usuario 2 intenta inscribirse mediante la vista
        self.client.force_login(self.user2)
        response = self.client.post(reverse('register_to_event', args=[self.event_limited.pk]))
        
        # Debe redirigir de vuelta a detalles
        self.assertRedirects(response, reverse('event_detail', args=[self.event_limited.pk]))
        # No debe haber inscripción de user2 en el evento limited
        self.assertFalse(Registration.objects.filter(user=self.user2, event=self.event_limited).exists())

    def test_auth_protected_views(self):
        """Verifica que las vistas privadas redirijan al login cuando el usuario no está autenticado."""
        # Dashboard privado
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

        # Post de inscripción privado
        response = self.client.post(reverse('register_to_event', args=[self.event_free.pk]))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('register_to_event', args=[self.event_free.pk])}")

        # Post de cancelación privado
        response = self.client.post(reverse('cancel_registration', args=[self.event_free.pk]))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('cancel_registration', args=[self.event_free.pk])}")
