from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

# Obtenemos el modelo de usuario activo en el proyecto de Django de forma segura.
# En este caso, retornará nuestro Custom User Model ('events.User').
User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    """
    Formulario personalizado de Registro de Usuarios.
    Hereda de 'UserCreationForm' que provee Django para el registro básico (username y password).
    Lo extendemos para solicitar obligatoriamente email, dni y fecha de nacimiento.
    """
    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={'placeholder': 'ejemplo@correo.com'})
    )
    dni = forms.CharField(
        required=True,
        max_length=20,
        label="DNI",
        widget=forms.TextInput(attrs={'placeholder': 'Sin puntos ni guiones'})
    )
    birth_date = forms.DateField(
        required=True,
        label="Fecha de nacimiento",
        # Usamos el widget DateInput con tipo 'date' para que el navegador muestre un calendario nativo.
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta(UserCreationForm.Meta):
        # Meta heredada define el modelo de datos y los campos visibles del formulario.
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'dni', 'birth_date')

    def __init__(self, *args, **kwargs):
        """
        Constructor del formulario.
        Sobrescribimos el constructor para recorrer dinámicamente cada uno de los campos
        del formulario y agregarles la clase CSS 'form-control'. Esto nos evita tener que
        escribir a mano las clases CSS para cada campo, permitiendo un diseño visual estilizado
        y coherente de forma automatizada.
        """
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            existing_classes = field.widget.attrs.get('class', '')
            # Concatenamos la clase 'form-control' a las que ya tuvieran los campos por defecto.
            field.widget.attrs['class'] = f"{existing_classes} form-control".strip()

    def clean_dni(self):
        """
        Validación personalizada para el campo 'dni'.
        Django ejecuta automáticamente métodos que tengan la estructura 'clean_<nombre_campo>'.
        Sirve para aplicar lógica de negocios y limpieza de datos antes de guardar en la BD.
        """
        # Obtenemos el valor enviado en la petición.
        dni = self.cleaned_data.get('dni')
        
        # 1. Limpiamos espacios en blanco accidentales que pudiera tener.
        dni = dni.strip()
        
        # 2. Validamos que solo contenga dígitos numéricos (sin puntos, guiones ni letras).
        if not dni.isdigit():
            raise forms.ValidationError("El DNI debe contener únicamente números.")
            
        # 3. Validamos que el DNI tenga un rango de longitud razonable (Argentina: 7 u 8 dígitos habitualmente).
        if len(dni) < 7 or len(dni) > 10:
            raise forms.ValidationError("El DNI debe tener una longitud de entre 7 y 10 dígitos.")
            
        # Retornamos el valor limpio y validado.
        return dni
