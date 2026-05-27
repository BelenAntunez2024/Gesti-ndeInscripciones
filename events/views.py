from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from django.contrib import messages
from django.urls import reverse_lazy
from django.db import IntegrityError
from django.db.models import Q
from .models import Event, Registration, User
from .forms import CustomUserCreationForm

class EventListView(ListView):
    """
    Vista que renderiza la lista de eventos deportivos.
    Hereda de 'ListView' para simplificar la consulta y paginación de objetos.
    """
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'
    paginate_by = 6  # Django paginará automáticamente los eventos en grupos de 6.

    def get_queryset(self):
        """
        Sobrescribe la consulta base para filtrar eventos según la búsqueda del usuario.
        """
        queryset = super().get_queryset()
        
        # Obtenemos los parámetros GET 'q' (búsqueda de texto) y 'location' (ubicación).
        query = self.request.GET.get('q')
        location = self.request.GET.get('location')
        
        if query:
            # Q() permite realizar consultas complejas con operadores lógicos OR (|).
            # Buscaremos coincidencias en el título O en la descripción.
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        if location:
            # Filtra eventos que pertenezcan a la ubicación seleccionada.
            queryset = queryset.filter(location__icontains=location)
            
        return queryset

    def get_context_data(self, **kwargs):
        """
        Inyecta variables adicionales al contexto de la plantilla.
        """
        context = super().get_context_data(**kwargs)
        
        # values_list('location', flat=True).distinct() nos da una lista única de ubicaciones
        # existentes en la base de datos para alimentar el menú desplegable del buscador.
        context['locations'] = Event.objects.values_list('location', flat=True).distinct()
        
        # Mantenemos los valores de búsqueda en el formulario tras enviar la petición.
        context['q'] = self.request.GET.get('q', '')
        context['selected_location'] = self.request.GET.get('location', '')
        return context


class EventDetailView(DetailView):
    """
    Vista detallada para un evento específico.
    """
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'

    def get_context_data(self, **kwargs):
        """
        Verifica si el usuario logueado ya está inscrito a este evento específico.
        """
        context = super().get_context_data(**kwargs)
        
        if self.request.user.is_authenticated:
            # Buscamos si existe una inscripción activa ('registered') del usuario para este evento.
            reg = Registration.objects.filter(
                user=self.request.user,
                event=self.object,
                status='registered'
            ).first()
            context['is_registered'] = reg is not None
        else:
            context['is_registered'] = False
            
        return context


class RegisterView(CreateView):
    """
    Vista para el registro de nuevos usuarios en la plataforma.
    Hereda de 'CreateView' para manejar de forma automatizada la carga e inserción del formulario.
    """
    form_class = CustomUserCreationForm
    template_name = 'events/register.html'
    
    # Redirecciona al login una vez que el usuario se registra con éxito.
    success_url = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        """
        Redirecciona al listado de eventos si un usuario ya autenticado intenta acceder al registro.
        """
        if request.user.is_authenticated:
            return redirect('event_list')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Acción que se ejecuta una vez que el formulario de registro es válido.
        Añadimos un mensaje de éxito que se mostrará en la pantalla del usuario.
        """
        response = super().form_valid(form)
        messages.success(
            self.request, 
            f"¡Registro exitoso para {form.cleaned_data.get('username')}! Ya puedes iniciar sesión."
        )
        return response


class CustomLoginView(LoginView):
    """
    Vista para el inicio de sesión.
    Hereda de 'LoginView' provista por el módulo de autenticación de Django.
    """
    template_name = 'events/login.html'
    
    def dispatch(self, request, *args, **kwargs):
        """
        Redirecciona si un usuario ya autenticado intenta acceder al login.
        """
        if request.user.is_authenticated:
            return redirect('event_list')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Inyecta un mensaje flash de bienvenida al iniciar sesión correctamente.
        """
        response = super().form_valid(form)
        messages.success(self.request, f"¡Bienvenido de nuevo, {self.request.user.username}!")
        return response


class CustomLogoutView(View):
    """
    Vista de cierre de sesión.
    En Django 5.0, el LogoutView predeterminado requiere peticiones de tipo POST por seguridad.
    Esta vista personalizada acepta tanto GET como POST para dar flexibilidad a la interfaz de usuario.
    """
    def get(self, request):
        logout(request)
        messages.info(request, "Has cerrado sesión correctamente.")
        return redirect('event_list')

    def post(self, request):
        logout(request)
        messages.info(request, "Has cerrado sesión correctamente.")
        return redirect('event_list')


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Panel privado del usuario.
    'LoginRequiredMixin' garantiza que solo usuarios autenticados puedan acceder.
    Si un invitado intenta entrar, será redirigido al login automáticamente.
    """
    template_name = 'events/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Filtramos únicamente las inscripciones activas ('registered') del usuario autenticado.
        # select_related('event') realiza un JOIN SQL para cargar la información de los eventos
        # de forma eficiente y evitar el problema de consultas N+1 en base de datos.
        registrations = Registration.objects.filter(
            user=self.request.user,
            status='registered'
        ).select_related('event')
        
        context['registrations'] = registrations
        return context


class RegisterToEventView(LoginRequiredMixin, View):
    """
    Controlador que maneja la inscripción de un usuario a un evento deportivo.
    Solo admite peticiones de tipo POST para evitar inscripciones no intencionadas (por ejemplo, a través de enlaces GET).
    """
    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        
        # 1. Comprobamos si el evento ya está lleno
        if event.is_full():
            # Verificamos si el usuario ya cuenta con una inscripción activa en este evento.
            reg_exists = Registration.objects.filter(
                user=request.user, 
                event=event, 
                status='registered'
            ).exists()
            
            # Si no está inscrito y el evento está lleno, impedimos la acción y enviamos mensaje de error.
            if not reg_exists:
                messages.error(request, "Lo sentimos, no quedan cupos disponibles para este evento.")
                return redirect('event_detail', pk=pk)
        
        # 2. get_or_create busca si ya existe un registro de inscripción (sea cancelado o activo)
        # o crea uno nuevo si nunca existió relación. Esto evita violaciones a la restricción única.
        reg, created = Registration.objects.get_or_create(
            user=request.user,
            event=event,
            defaults={'status': 'registered'}
        )
        
        # Si el registro ya existía anteriormente en la BD
        if not created:
            if reg.status == 'registered':
                # Si ya estaba inscrito de forma activa.
                messages.warning(request, "Ya estás inscrito en este evento.")
            else:
                # Si estaba registrado pero en estado 'cancelled' (cancelado), lo reactivamos.
                reg.status = 'registered'
                reg.save()
                messages.success(request, f"¡Te has inscrito exitosamente a {event.title}!")
        else:
            # Si se creó la fila de relación por primera vez en la BD.
            messages.success(request, f"¡Te has inscrito exitosamente a {event.title}!")
            
        return redirect('event_detail', pk=pk)


class CancelRegistrationView(LoginRequiredMixin, View):
    """
    Controlador para cancelar la inscripción de un usuario a un evento deportivo.
    """
    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        
        # Buscamos la inscripción activa del usuario logueado en dicho evento.
        reg = Registration.objects.filter(
            user=request.user,
            event=event,
            status='registered'
        ).first()
        
        if reg:
            # En lugar de borrar la fila física de la BD, actualizamos su estado a 'cancelled'.
            # Esto es ideal para conservar historial estadístico de inscripciones y cancelaciones.
            reg.status = 'cancelled'
            reg.save()
            messages.success(request, f"Has cancelado tu inscripción al evento {event.title}.")
        else:
            messages.error(request, "No estás inscrito en este evento o tu inscripción ya estaba cancelada.")
            
        # Redirección contextual dinámica:
        # El parámetro 'next' indica desde dónde provino la acción (ej: del panel de control o del detalle del evento).
        next_url = request.GET.get('next', 'dashboard')
        if next_url == 'detail':
            return redirect('event_detail', pk=pk)
        return redirect('dashboard')
