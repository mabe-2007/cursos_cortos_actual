from django.shortcuts import render, redirect
from django.views import View
from usuarios.forms import PersonaForm
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import Group
from usuarios.models import Persona
from django.contrib.auth.decorators import login_required

def login_view(request):
    if request.method == "POST":
        try:


            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Verifica si el usuario está activo
                if user.is_active:
                    # Verifica si el usuario está verificado (según tu modelo Persona)
                    if getattr(user, 'es_verificado', True):  # Si no tiene el campo, asume True
                        auth_login(request, user)
                        messages.success(request, f'¡Bienvenido, {user.first_name or user.username}!')

                        # Redirige a 'next' si existe, si no, a registro (o donde prefieras)
                        next_url = request.GET.get('next') or request.POST.get('next') or 'oferta:crear_oferta'
                        return redirect(next_url)
                    else:
                        messages.error(request, 'Tu cuenta no ha sido verificada. Contacta al administrador.')
                else:
                    messages.error(request, 'Tu cuenta está desactivada. Contacta al soporte.')
            
            else:
                # Mensaje genérico para evitar ataques de fuerza bruta
                messages.error(request, 'Usuario o contraseña incorrectos.')
        except Exception as e:
            # Mensaje de error en caso de excepción
            messages.error(request, f'Error al enviar respuesta: {e}')
    return render(request, "usuarios/login.html")

def ingresar(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Verifica si el usuario está activo
            if user.is_active:
                # Verifica si el usuario está verificado (según tu modelo Persona)
                if getattr(user, 'es_verificado', True):  # Si no tiene el campo, asume True
                    auth_login(request, user)
                    messages.success(request, f'¡Bienvenido, {user.first_name or user.username}!')

                    # Redirige a 'next' si existe, si no, a registro (o donde prefieras)
                    next_url = request.GET.get('next') or request.POST.get('next') or 'home:home'
                    return redirect(next_url)
                else:
                    messages.error(request, 'Tu cuenta no ha sido verificada. Contacta al administrador.')
            else:
                messages.error(request, 'Tu cuenta está desactivada. Contacta al soporte.')
        else:
            # Mensaje genérico para evitar ataques de fuerza bruta
            messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, "usuarios/login.html")

class Registro(View):
    def get(self, request):
        form = PersonaForm()
        return render(request, "usuarios/registrar.html", {'form': form})

    def post(self, request):
        form = PersonaForm(request.POST)
        if form.is_valid():
            user = form.save()  # Guarda el usuario
            email = form.cleaned_data['email']

            # 🔁 Define reglas por dominio de correo
            if email.endswith('@sena.edu.co'):
                rol = 'Instructor'
            else:
                rol = 'Invitado'

            # 🔁 Asigna el grupo existente en el admin
            grupo, created = Group.objects.get_or_create(name=rol)
            user.groups.add(grupo)

            messages.success(request, f'¡Registro exitoso! Bienvenido {rol}.')
            return redirect('login')  # 👈 ¡Cambiado a 'login'!

        else:
            return render(request, "usuarios/registrar.html", {'form': form})