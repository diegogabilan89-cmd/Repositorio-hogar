
import re

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse


# ==========================================================
# REGISTRO DE USUARIOS
# ==========================================================

def registro(request):

    # Si se accede mediante GET, mostrar el formulario.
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
            "form": {},
        })

    # Procesar el formulario.
    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        correo = request.POST.get("email", "").strip().lower()
        confirmar_correo = request.POST.get("email2", "").strip().lower()

        password = request.POST.get("password", "")
        confirmar_password = request.POST.get("password2", "")

        errores_campos = {}

        # --------------------------------------------------
        # VALIDAR NOMBRE DE USUARIO
        # --------------------------------------------------

        if not username:
            errores_campos["username"] = (
                "El nombre de usuario es obligatorio."
            )

        elif len(username) > 150:
            errores_campos["username"] = (
                "El nombre de usuario no puede superar los 150 caracteres."
            )

        elif User.objects.filter(username__iexact=username).exists():
            errores_campos["username"] = (
                "Este nombre de usuario ya está registrado. Elegí otro."
            )

        # --------------------------------------------------
        # VALIDAR CORREO ELECTRÓNICO
        # --------------------------------------------------

        if not correo:

            errores_campos["email"] = (
                "El correo electrónico es obligatorio."
            )

        else:

            try:
                validate_email(correo)

            except ValidationError:
                errores_campos["email"] = (
                    "Ingresá un correo electrónico válido."
                )

            else:

                # Evitar correos duplicados, sin importar mayúsculas
                # o minúsculas.
                if User.objects.filter(email__iexact=correo).exists():

                    errores_campos["email"] = (
                        "Este correo electrónico ya está registrado. "
                        "Utilizá otro."
                    )

        # --------------------------------------------------
        # CONFIRMAR CORREO ELECTRÓNICO
        # --------------------------------------------------

        if not confirmar_correo:

            errores_campos["email2"] = (
                "Debés confirmar tu correo electrónico."
            )

        elif correo != confirmar_correo:

            errores_campos["email2"] = (
                "Los correos electrónicos no coinciden."
            )

        # --------------------------------------------------
        # VALIDAR CONTRASEÑA
        # --------------------------------------------------

        if not password:

            errores_campos["password"] = (
                "La contraseña es obligatoria."
            )

        else:

            if len(password) < 8:
                errores_campos["password"] = (
                    "La contraseña debe tener al menos 8 caracteres."
                )

            elif not re.search(r"[A-Z]", password):
                errores_campos["password"] = (
                    "La contraseña debe contener al menos una mayúscula."
                )

            elif not re.search(r"[a-z]", password):
                errores_campos["password"] = (
                    "La contraseña debe contener al menos una minúscula."
                )

            elif not re.search(r"\d", password):
                errores_campos["password"] = (
                    "La contraseña debe contener al menos un número."
                )

            elif not re.search(r"[^A-Za-z0-9]", password):
                errores_campos["password"] = (
                    "La contraseña debe contener al menos un carácter especial."
                )

        # --------------------------------------------------
        # CONFIRMAR CONTRASEÑA
        # --------------------------------------------------

        if not confirmar_password:

            errores_campos["password2"] = (
                "Debés confirmar tu contraseña."
            )

        elif password != confirmar_password:

            errores_campos["password2"] = (
                "Las contraseñas no coinciden."
            )

        # --------------------------------------------------
        # SI HAY ERRORES, VOLVER AL FORMULARIO
        # --------------------------------------------------

        if errores_campos:

            return render(request, "registro.html", {
                "error": "Revisá los campos indicados.",
                "errores_campos": errores_campos,
                "form": {
                    "username": username,
                    "email": correo,
                    "email2": confirmar_correo,
                },
            })

        # --------------------------------------------------
        # CREAR USUARIO
        # --------------------------------------------------

        try:

            with transaction.atomic():

                # Segunda comprobación antes de crear la cuenta.
                if User.objects.filter(
                    email__iexact=correo
                ).exists():

                    raise ValueError(
                        "Este correo electrónico ya está registrado."
                    )

                if User.objects.filter(
                    username__iexact=username
                ).exists():

                    raise ValueError(
                        "Este nombre de usuario ya está registrado."
                    )

                usuario = User.objects.create_user(
                    username=username,
                    email=correo,
                    password=password
                )

        except ValueError as e:

            return render(request, "registro.html", {
                "error": str(e),
                "errores_campos": {
                    "registro": str(e)
                },
                "form": {
                    "username": username,
                    "email": correo,
                    "email2": confirmar_correo,
                },
            })

        except IntegrityError:

            return render(request, "registro.html", {
                "error": (
                    "No se pudo completar el registro. "
                    "El usuario o correo podría estar registrado."
                ),
                "errores_campos": {
                    "registro": (
                        "Verificá el nombre de usuario y el correo electrónico."
                    )
                },
                "form": {
                    "username": username,
                    "email": correo,
                    "email2": confirmar_correo,
                },
            })

        # --------------------------------------------------
        # REGISTRO EXITOSO
        # --------------------------------------------------

        request.session["registro_completado"] = True
        request.session["usuario_registrado"] = usuario.username

        return redirect("registro")


# ==========================================================
# VERIFICAR DISPONIBILIDAD DEL NOMBRE DE USUARIO
# ==========================================================

def verificar_usuario(request):

    username = request.GET.get("username", "").strip()

    if not username:

        return JsonResponse({
            "disponible": False,
            "mensaje": ""
        })

    if User.objects.filter(username__iexact=username).exists():

        return JsonResponse({
            "disponible": False,
            "mensaje": "Este nombre de usuario ya está registrado."
        })

    return JsonResponse({
        "disponible": True,
        "mensaje": "Nombre de usuario disponible."
    })


# ==========================================================
# INICIAR SESIÓN
# ==========================================================

def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:

            login(request, usuario)

            return redirect("dashboard")

        else:

            messages.error(
                request,
                "Nombre de usuario o contraseña incorrectos."
            )

    return render(request, "login.html")



def logout_view(request):

    logout(request)

    return redirect("login")
def verificar_correo(request):

    correo = request.GET.get("email", "").strip().lower()

    if not correo:
        return JsonResponse({
            "disponible": False,
            "mensaje": ""
        })

    if User.objects.filter(email__iexact=correo).exists():
        return JsonResponse({
            "disponible": False,
            "mensaje": "Este correo electrónico ya está registrado. Utilizá otro."
        })

    return JsonResponse({
        "disponible": True,
        "mensaje": "Correo electrónico disponible."
    })