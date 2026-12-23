from django.urls import path
from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("verificar-usuario/", views.verificar_usuario, name="verificar_usuario"),
   path("login/", views.login_view, name="login"),
   path("logout/", views.logout_view, name="logout"),
   path(
    "verificar-correo/",
    views.verificar_correo,
    name="verificar_correo"
),
]