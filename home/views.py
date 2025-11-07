from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.urls import reverse

role_home_map = {
    "Instructor": "home/instructor.html",
    "coordinador": "home/home_coordinador.html",
    "funcionario": "home/home_funcionario.html",
    "Invitado": "home/home_invitado.html",
}

app_name = 'home'

@login_required
def home(request):
    user = request.user
    grupo = user.groups.first()
    grupo_nombre = grupo.name if grupo else 'Invitado'  # ← Aquí evitas None

    # Si el usuario no tiene grupo, por defecto es Invitado
    if not grupo:
        grupo_nombre = 'Invitado'

    template = role_home_map.get(grupo_nombre, 'home/home_invitado.html')
    css_filename = f'css/home_{grupo_nombre.lower()}.css'  # Ahora seguro

    return render(
        request,
        template,
        {
            'css_file': css_filename,
            'grupo_nombre': grupo_nombre,
        }
    )