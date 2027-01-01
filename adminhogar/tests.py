
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegistroTests(TestCase):

    def datos(self, **cambios):
        datos = {
            "username": "usuario_prueba",
            "email": "prueba@correo.com",
            "email2": "prueba@correo.com",
            "password": "Segura#123",
            "password2": "Segura#123",
        }
        datos.update(cambios)
        return datos

    def test_ca01_no_registra_usuario_repetido(self):
        User.objects.create_user(
            "usuario_prueba",
            "a@correo.com",
            "Segura#123"
        )

        self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertEqual(User.objects.count(), 1)
def test_ca02_no_registra_correo_repetido(self):
    User.objects.create_user(
        "otro",
        "prueba@correo.com",
        "Segura#123"
    )

    self.client.post(
        reverse("registro"),
        self.datos()
    )

    self.assertEqual(User.objects.count(), 1)

    def test_ca02_no_permite_correo_repetido(self):
        User.objects.create_user(
            username="otro",
            email="prueba@correo.com",
            password="Segura#123"
        )

        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertEqual(User.objects.count(), 1)
        self.assertIn("email", respuesta.context["errores_campos"])


    def test_ca02_no_permite_correo_invalido(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(email="correo_invalido", email2="correo_invalido")
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("email", respuesta.context["errores_campos"])
def test_ca02_no_permite_campos_obligatorios_vacios(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "",
                "email": "",
                "email2": "",
                "password": "",
                "password2": "",
            }
        )

        self.assertEqual(User.objects.count(), 0)

        errores = respuesta.context["errores_campos"]

        for campo in [
            "username",
            "email",
            "email2",
            "password",
            "password2",
        ]:
            self.assertIn(campo, errores)