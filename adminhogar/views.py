from django.shortcuts import render, redirect

# Create your views here.
import re
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render


def registro(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        correo = request.POST.get("correo", "").strip().lower()
        confirmar_correo = request.POST.get("confirmar_correo", "").strip().lower()
        password = request.POST.get("password", "")
        confirmar = request.POST.get("confirmar_password", "")

        errores = {}
        contexto = {
            "username": username,
            "correo": correo,
            "confirmar_correo": confirmar_correo,
            "errores": errores,
        }

        # CA-02 y CA-03: campos obligatorios y usuario único
        if not username:
            errores["username"] = "El nombre de usuario es obligatorio."
        elif User.objects.filter(username__iexact=username).exists():
            errores["username"] = "Este nombre de usuario ya está registrado."

        # CA-01 y CA-02: correo obligatorio, único y confirmación
        if not correo:
            errores["correo"] = "El correo electrónico es obligatorio."
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo):
            errores["correo"] = "Ingresa un correo electrónico válido."
        elif User.objects.filter(email__iexact=correo).exists():
            errores["correo"] = "Este correo ya está registrado."

        if not confirmar_correo:
            errores["confirmar_correo"] = "Debes confirmar tu correo electrónico."
        elif correo and correo != confirmar_correo:
            errores["confirmar_correo"] = "Los correos electrónicos no coinciden."

        # CA-06: requisitos de contraseña
        if not password:
            errores["password"] = "La contraseña es obligatoria."
        else:
            faltantes = []
            if len(password) < 8:
                faltantes.append("mínimo 8 caracteres")
            if not re.search(r"[A-Z]", password):
                faltantes.append("una mayúscula")
            if not re.search(r"[a-z]", password):
                faltantes.append("una minúscula")
            if not re.search(r"\d", password):
                faltantes.append("un número")
            if not re.search(r"[^A-Za-z0-9]", password):
                faltantes.append("un carácter especial")
            if faltantes:
                errores["password"] = "La contraseña debe incluir: " + ", ".join(faltantes) + "."

        # CA-05: confirmación de contraseña
        if not confirmar:
            errores["confirmar_password"] = "Debes confirmar la contraseña."
        elif password and password != confirmar:
            errores["confirmar_password"] = "Ambas contraseñas deben coincidir."

        if errores:
            return render(request, "registro.html", contexto)

        # CA-04: create_user cifra la contraseña con hash automáticamente
        User.objects.create_user(
            username=username,
            email=correo,
            password=password,
        )

        messages.success(
            request,
            "Tu cuenta fue creada correctamente. Ya puedes iniciar sesión.",
        )
        return redirect("login")

    return render(request, "registro.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("registro")
        messages.error(request, "Usuario o contraseña incorrectos.")
    return render(request, "login.html")