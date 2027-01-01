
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

    # CA-1: Evitar nombres de usuario duplicados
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

    # CA-2: Evitar correos electrónicos duplicados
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

    # CA-3: Validar la seguridad de la contraseña
    def test_ca03_password_menos_de_8_caracteres(self):
        self.client.post(
            reverse("registro"),
            self.datos(password="Abc#123", password2="Abc#123")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca03_password_sin_mayuscula(self):
        self.client.post(
            reverse("registro"),
            self.datos(password="segura#123", password2="segura#123")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca03_password_sin_minuscula(self):
        self.client.post(
            reverse("registro"),
            self.datos(password="SEGURA#123", password2="SEGURA#123")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca03_password_sin_numero(self):
        self.client.post(
            reverse("registro"),
            self.datos(password="Segura#abc", password2="Segura#abc")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca03_password_sin_caracter_especial(self):
        self.client.post(
            reverse("registro"),
            self.datos(password="Segura123", password2="Segura123")
        )
        self.assertEqual(User.objects.count(), 0)

    def test_ca03_password_segura_permite_registro(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertRedirects(respuesta, reverse("registro"))

        usuario = User.objects.get(username="usuario_prueba")
        self.assertTrue(usuario.check_password("Segura#123"))
    def test_ca03_no_permite_nombre_usuario_repetido(self):
        # Crear un usuario que ya existe
        User.objects.create_user(
            username="usuario_prueba",
            email="existente@correo.com",
            password="Segura#123"
        )

        # Intentar registrar otro usuario con el mismo nombre
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(
                username="usuario_prueba",
                email="nuevo@correo.com",
                email2="nuevo@correo.com"
            )
        )

        
        self.assertEqual(User.objects.count(), 1)

        
        self.assertIn("username", respuesta.context["errores_campos"])