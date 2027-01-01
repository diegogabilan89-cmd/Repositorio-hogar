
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

    def test_ca01_formulario_muestra_campos(self):
        respuesta = self.client.get(reverse("registro"))

        self.assertEqual(respuesta.status_code, 200)

        self.assertContains(respuesta, 'name="username"')
        self.assertContains(respuesta, 'name="email"')
        self.assertContains(respuesta, 'name="email2"')
        self.assertContains(respuesta, 'name="password"')
        self.assertContains(respuesta, 'name="password2"')

    def test_ca01_campos_obligatorios(self):
        respuesta = self.client.post(
            reverse("registro"),
            {}
        )

        self.assertEqual(User.objects.count(), 0)

     
