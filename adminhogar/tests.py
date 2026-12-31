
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

    # ======================================================
    # CA-01: FORMULARIO DE REGISTRO
    # ======================================================

    def test_ca01_muestra_los_cinco_campos(self):
        respuesta = self.client.get(reverse("registro"))

        self.assertEqual(respuesta.status_code, 200)

        for campo in [
            'name="username"',
            'name="email"',
            'name="email2"',
            'name="password"',
            'name="password2"',
        ]:
            self.assertContains(respuesta, campo)

    def test_ca01_registro_con_datos_validos(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            User.objects.filter(username="usuario_prueba").exists()
        )

    def test_ca01_no_permite_correos_diferentes(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(email2="otro@correo.com")
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("email2", respuesta.context["errores_campos"])

    def test_ca01_no_permite_contrasenas_diferentes(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(password2="Otra#123")
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("password2", respuesta.context["errores_campos"])

   