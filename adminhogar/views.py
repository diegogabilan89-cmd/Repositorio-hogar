
import re

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.http import HttpResponse
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.html import format_html
from django.utils.http import (
    url_has_allowed_host_and_scheme,
    urlsafe_base64_decode,
    urlsafe_base64_encode,
)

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
                    password=password,
                    is_active=False,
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

def login_view(request):
    siguiente = request.POST.get("next") or request.GET.get("next", "")
    contexto = {
        "next": siguiente,
        "saved_username": request.COOKIES.get("usuario_recordado")
        or request.GET.get("username", ""),
    }

    if request.method == "POST":
        dato = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        cuenta = (
            User.objects.filter(username__iexact=dato).first()
            or User.objects.filter(email__iexact=dato).first()
        )

        # Si la cuenta existe, la clave coincide y aún no está activada -> mostrar botón en login.html
        if cuenta and cuenta.check_password(password) and not cuenta.is_active:
            uidb64 = urlsafe_base64_encode(force_bytes(cuenta.pk))
            token = default_token_generator.make_token(cuenta)
            url_activacion = reverse(
                "activar_cuenta",
                kwargs={"uidb64": uidb64, "token": token},
            )
            contexto["error"] = "Tu cuenta aún no ha sido activada. Actívala primero con el botón de abajo."
            contexto["url_activacion"] = url_activacion
            contexto["saved_username"] = dato
            return render(request, "login.html", contexto)

        auth_username = cuenta.username if cuenta else dato
        usuario = authenticate(request, username=auth_username, password=password)

        if usuario is not None:
            login(request, usuario)
            if not url_has_allowed_host_and_scheme(
                    siguiente, allowed_hosts={request.get_host()},
                    require_https=request.is_secure()):
                siguiente = "dashboard"
            respuesta = redirect(siguiente)
            if request.POST.get("recordar_usuario"):
                respuesta.set_cookie("usuario_recordado", dato,
                                     max_age=2592000, httponly=True,
                                     samesite="Lax")
            else:
                respuesta.delete_cookie("usuario_recordado")
            return respuesta

        contexto["error"] = "Usuario o contraseña incorrectos."
        contexto["saved_username"] = dato

    return render(request, "login.html", contexto)


@login_required(login_url="login")
def dashboard_view(request):
    return HttpResponse(format_html(
        '<h1>Bienvenido, {}</h1><a href="{}">Cerrar sesión</a>',
        request.user.username, reverse("logout")))



def recuperar_password_view(request):
    contexto = {}

    if request.method == "POST":
        # SEGUNDA ETAPA: guardar nueva contraseña
        if request.POST.get("cambiar_password") == "1":
            usuario_id = request.session.get("recuperacion_usuario_id")
            usuario = User.objects.filter(pk=usuario_id, is_active=True).first()

            if not usuario:
                request.session.pop("recuperacion_usuario_id", None)
                contexto["error"] = "La sesión de recuperación expiró. Volvé a verificar tus datos."
                return render(request, "recuperar_password.html", contexto)

            password = request.POST.get("password", "")
            confirmar = request.POST.get("password2", "")
            errores = {}

            if not password:
                errores["password"] = "La nueva contraseña es obligatoria."
            elif len(password) < 8:
                errores["password"] = "Debe tener al menos 8 caracteres."
            elif not re.search(r"[A-Z]", password):
                errores["password"] = "Debe contener una mayúscula."
            elif not re.search(r"[a-z]", password):
                errores["password"] = "Debe contener una minúscula."
            elif not re.search(r"\d", password):
                errores["password"] = "Debe contener un número."
            elif not re.search(r"[^A-Za-z0-9]", password):
                errores["password"] = "Debe contener un carácter especial."

            if not confirmar:
                errores["password2"] = "Debés confirmar la contraseña."
            elif password != confirmar:
                errores["password2"] = "Las contraseñas no coinciden."

            if errores:
                return render(request, "recuperar_password.html", {
                    "mostrar_formulario": True,
                    "usuario_encontrado": usuario.username,
                    "correo": usuario.email,
                    "errores_campos": errores,
                })

            usuario.set_password(password)
            usuario.save()
            request.session.pop("recuperacion_usuario_id", None)

            messages.success(
                request,
                "Tu contraseña fue actualizada correctamente. Ya podés iniciar sesión."
            )
            return redirect("login")

        # PRIMERA ETAPA: verificar usuario y correo asociado
        username = request.POST.get("username", "").strip()
        correo = request.POST.get("email", "").strip().lower()

        if not username or not correo:
            contexto["error"] = "Ingresá tu nombre de usuario y correo electrónico."
            return render(request, "recuperar_password.html", contexto)

        usuario = User.objects.filter(username__iexact=username).first()

        if not usuario:
            contexto["error"] = "No encontramos una cuenta con ese nombre de usuario."
        elif usuario.email.lower() != correo:
            contexto["error"] = "El correo ingresado no coincide con el asociado a esa cuenta."
        elif not usuario.is_active:
            contexto["error"] = "Tu cuenta todavía no está activada. Actívala primero desde el inicio de sesión."
        else:
            request.session["recuperacion_usuario_id"] = usuario.pk
            contexto = {
                "mostrar_formulario": True,
                "usuario_encontrado": usuario.username,
                "correo": usuario.email,
            }

    return render(request, "recuperar_password.html", contexto)

def reset_password_confirmar_view(request, uidb64, token):
    return redirect("recuperar_password")


def reset_password_confirmar_view(request, uidb64, token):
    try:
        usuario = User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (ValueError, OverflowError, User.DoesNotExist):
        usuario = None

    valido = usuario is not None and default_token_generator.check_token(usuario, token)
    formulario = None
    if valido:
        formulario = SetPasswordForm(usuario, request.POST or None)
        if request.method == "POST" and formulario.is_valid():
            nueva = formulario.cleaned_data["new_password1"]
            reglas = [r".{8,}", r"[A-Z]", r"[a-z]", r"\d", r"[^A-Za-z0-9]"]
            if all(re.search(regla, nueva) for regla in reglas):
                formulario.save()
                return redirect("login")
            formulario.add_error(
                "new_password1",
                "Usá 8 caracteres o más, con mayúscula, minúscula, número y símbolo.")

    return render(request, "reset_password_confirmar.html",
                  {"valido": valido, "form": formulario})


def activar_cuenta_view(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        usuario = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        usuario = None

    if usuario is not None and default_token_generator.check_token(usuario, token):
        if not usuario.is_active:
            usuario.is_active = True
            usuario.save(update_fields=["is_active"])
        return render(request, "activacion_resultado.html", {
            "exito": True,
            "mensaje": "Tu cuenta fue activada correctamente. Ya podés iniciar sesión.",
        })

    return render(request, "activacion_resultado.html", {
        "exito": False,
        "mensaje": "El enlace de activación es inválido o ya expiró.",
    })