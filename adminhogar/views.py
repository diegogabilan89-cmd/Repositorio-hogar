
import re
from django.shortcuts import render, redirect
from django.contrib.auth.models import User


def registro(request):

    # Mostrar confirmación después de crear la cuenta
    if request.method == "GET":

        registro_completado = request.session.pop(
            "registro_completado", False
        )

        usuario_registrado = request.session.pop(
            "usuario_registrado", ""
        )

        return render(request, "registro.html", {
            "registro_completado": registro_completado,
            "usuario_registrado": usuario_registrado,
        })

    if request.method == "POST":

        # Obtener datos del formulario HTML
        username = request.POST.get("username", "").strip()
        correo = request.POST.get("email", "").strip().lower()
        confirmar_correo = request.POST.get("email2", "").strip().lower()
        password = request.POST.get("password", "")
        confirmar = request.POST.get("password2", "")

        errores = []

        # CA-01: nombre de usuario obligatorio y único
        if not username:
            errores.append("El nombre de usuario es obligatorio.")

        elif User.objects.filter(username__iexact=username).exists():
            errores.append("Este nombre de usuario ya está registrado.")

        # CA-02: validar correo electrónico
        if not correo:
            errores.append("El correo electrónico es obligatorio.")

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo):
            errores.append("Ingresa un correo electrónico válido.")

        elif User.objects.filter(email__iexact=correo).exists():
            errores.append("Este correo electrónico ya está registrado.")

        # CA-03: confirmar correo
        if not confirmar_correo:
            errores.append("Debes confirmar tu correo electrónico.")

        elif correo != confirmar_correo:
            errores.append("Los correos electrónicos no coinciden.")

        # CA-04: validar contraseña
        if not password:
            errores.append("La contraseña es obligatoria.")

        else:
            if len(password) < 8:
                errores.append("La contraseña debe tener al menos 8 caracteres.")

            if not re.search(r"[A-Z]", password):
                errores.append("Debe contener al menos una letra mayúscula.")

            if not re.search(r"[a-z]", password):
                errores.append("Debe contener al menos una letra minúscula.")

            if not re.search(r"\d", password):
                errores.append("Debe contener al menos un número.")

            if not re.search(r"[^A-Za-z0-9]", password):
                errores.append("Debe contener al menos un carácter especial.")

        # CA-05: confirmar contraseña
        if not confirmar:
            errores.append("Debes confirmar tu contraseña.")

        elif password != confirmar:
            errores.append("Las contraseñas no coinciden.")

        # Si existen errores, volver al formulario
        if errores:

            contexto = {
                "error": " ".join(errores),
                "form": {
                    "username": username,
                    "email": correo,
                    "email2": confirmar_correo,
                }
            }

            return render(request, "registro.html", contexto)

        # CA-06: crear usuario y cifrar contraseña automáticamente
        usuario = User.objects.create_user(
            username=username,
            email=correo,
            password=password,
        )

        # Guardar confirmación temporal en la sesión
        request.session["registro_completado"] = True
        request.session["usuario_registrado"] = usuario.username

        # Redirigir al registro para mostrar la confirmación
        return redirect("registro")
def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        messages.error(
            request,
            "Usuario o contraseña incorrectos."
        )

    return render(request, "login.html")