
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

            # CA-02: Validación de datos

    def test_ca02_no_permite_correo_repetido(self):
        User.objects.create_user(
            username="otro_usuario",
            email="prueba@correo.com",
            password="Segura#123"
        )

        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertEqual(User.objects.count(), 1)
        self.assertIn("email", respuesta.context["errores_campos"])

    def test_ca02_no_permite_campos_vacios(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(
                username="",
                email="",
                email2="",
                password="",
                password2=""
            )
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertTrue(respuesta.context["errores_campos"])

    def test_ca02_no_permite_correo_invalido(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(
                email="correo_invalido",
                email2="correo_invalido"
            )
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("email", respuesta.context["errores_campos"])    # CA-03: Registro único (RN-01)
   
    def test_ca03_no_permite_usuario_repetido(self):
        User.objects.create_user(
            username="usuario_prueba",
            email="existente@correo.com",
            password="Segura#123"
        )

        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        self.assertEqual(User.objects.count(), 1)
        self.assertIn("username", respuesta.context["errores_campos"])

            # CA-04: Protección de contraseña
    def test_ca04_guarda_contrasena_con_hash(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos()
        )

        # Comprobar que el usuario fue registrado
        self.assertEqual(User.objects.count(), 1)

        # Recuperar el usuario
        usuario = User.objects.get(username="usuario_prueba")

        # Comprobar que no se almacena en texto plano
        self.assertNotEqual(usuario.password, "Segura#123")

        # Comprobar que Django reconoce la contraseña original
        self.assertTrue(usuario.check_password("Segura#123"))
       # CA-05: Confirmación de contraseña
    def test_ca05_no_permite_contrasenas_diferentes(self):
        respuesta = self.client.post(
            reverse("registro"),
            self.datos(password2="Otra#12345")
        )

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("password2", respuesta.context["errores_campos"])