# usuarios/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Persona, TipoIdentificacion  # 👈 Area eliminado


class PersonaForm(UserCreationForm):
    tipo_identificacion = forms.ModelChoiceField(
        queryset=TipoIdentificacion.objects.all(),
        empty_label="Seleccione tipo de identificación",
        widget=forms.Select(attrs={'class': 'form__select'}),
        required=True,
        label="Tipo de Identificación"
    )

    # ❌ Campo 'area' eliminado porque ya no existe en usuarios

    COORDINADORES = [
        ('', '--- Selecciona tu coordinador ---'),
        ('Javier Mauricio', 'Javier Mauricio (Coordinador de programas especiales)'),
        ('Franco Orlando Garzon', 'Franco Orlando Garzon'),
        ('Jose Alirio Cobo', 'Jose Alirio Cobo'),
        ('Leidy Ruiz', 'Leidy Ruiz'),
    ]

    coordinador = forms.ChoiceField(
        choices=COORDINADORES,
        required=False,
        widget=forms.Select(attrs={'class': 'form__select'}),
        label="Coordinador"
    )

    class Meta:
        model = Persona
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'telefono',
            'tipo_identificacion',
            'numero_identificacion',
            'coordinador',  # 👈 Mantenido (es un ChoiceField, no modelo)
            'password1',
            'password2',
        ]

        labels = {
            'username': 'Nombre de Usuario',
            'first_name': 'Nombres',
            'last_name': 'Apellidos',
            'email': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'numero_identificacion': 'Número de Identificación',
        }

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form__input', 'placeholder': 'Nombre de usuario'}),
            'first_name': forms.TextInput(attrs={'class': 'form__input', 'placeholder': 'Nombres'}),
            'last_name': forms.TextInput(attrs={'class': 'form__input', 'placeholder': 'Apellidos'}),
            'email': forms.EmailInput(attrs={'class': 'form__input', 'placeholder': 'ejemplo@correo.com'}),
            'telefono': forms.NumberInput(attrs={'class': 'form__input', 'placeholder': '3001234567'}),
            'numero_identificacion': forms.TextInput(attrs={'class': 'form__input', 'placeholder': '123456789'}),
        }

    # Validaciones personalizadas
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Persona.objects.filter(email=email).exists():
            raise forms.ValidationError("Este correo ya está registrado.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if Persona.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nombre de usuario ya está en uso.")
        return username

    def clean_numero_identificacion(self):
        numero = self.cleaned_data.get('numero_identificacion')
        if Persona.objects.filter(numero_identificacion=numero).exists():
            raise forms.ValidationError("Este número de identificación ya está registrado.")
        return numero