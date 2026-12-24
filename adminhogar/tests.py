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

    def test_muestra_el_formulario(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registro.html")

    def test_registro_correcto_crea_el_usuario(self):
        respuesta = self.client.post(reverse("registro"), self.datos())
        self.assertRedirects(respuesta, reverse("registro"))
        usuario = User.objects.get(username="usuario_prueba")
        self.assertTrue(usuario.check_password("Segura#123"))

    def test_correos_distintos_no_registran(self):
        self.client.post(reverse("registro"), self.datos(email2="otro@correo.com"))
        self.assertEqual(User.objects.count(), 0)

    def test_password_debil_no_registra(self):
        self.client.post(
            reverse("registro"), self.datos(password="abc", password2="abc")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_usuario_repetido_no_disponible(self):
        User.objects.create_user("usuario_prueba", "a@correo.com", "Segura#123")
        respuesta = self.client.get(
            reverse("verificar_usuario"), {"username": "USUARIO_PRUEBA"}
        )
        self.assertFalse(respuesta.json()["disponible"])

    def test_correo_repetido_no_disponible(self):
        User.objects.create_user("otro", "prueba@correo.com", "Segura#123")
        respuesta = self.client.get(
            reverse("verificar_correo"), {"email": "prueba@correo.com"}
        )
        self.assertFalse(respuesta.json()["disponible"])

    def test_ca01_no_registra_usuario_repetido(self):
        User.objects.create_user("usuario_prueba", "a@correo.com", "Segura#123")
        self.client.post(reverse("registro"), self.datos())
        self.assertEqual(User.objects.count(), 1)

    def test_ca01_usuario_obligatorio(self):
        self.client.post(reverse("registro"), self.datos(username=""))
        self.assertEqual(User.objects.count(), 0)

    def test_ca02_correo_invalido(self):
        self.client.post(
            reverse("registro"), self.datos(email="abc", email2="abc")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca02_no_registra_correo_repetido(self):
        User.objects.create_user("otro", "prueba@correo.com", "Segura#123")
        self.client.post(reverse("registro"), self.datos())
        self.assertEqual(User.objects.count(), 1)

    def test_ca05_passwords_distintas(self):
        self.client.post(reverse("registro"), self.datos(password2="Otra#1234"))
        self.assertEqual(User.objects.count(), 0)