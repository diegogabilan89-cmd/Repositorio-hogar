from django.urls import path
from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("verificar-usuario/", views.verificar_usuario, name="verificar_usuario"),
    path("login/", views.login_view, name="login") ,
   path("logout/", views.logout_view, name="logout"), 
 path("verificar-correo/", views.verificar_correo, name="verificar_correo"),
   path( "dashboard/", views.dashboard_view, name="dashboard"),
    path("recuperar-password/", views.recuperar_password_view, name="recuperar_password"),
    path("reset-password/<uidb64>/<token>/", views.reset_password_confirmar_view, name="reset_password_confirmar"),
    path("activar/<uidb64>/<token>/", views.activar_cuenta_view, name="activar_cuenta"),

]