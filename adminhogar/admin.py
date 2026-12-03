from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario


class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Roles", {"fields": ("es_administrador", "es_usuario")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Roles", {"fields": ("es_administrador", "es_usuario")}),
    )
    list_display = ("username", "email", "es_administrador", "es_usuario", "is_staff")
    list_filter = ("es_administrador", "es_usuario", "is_staff")


admin.site.register(Usuario, UsuarioAdmin)
