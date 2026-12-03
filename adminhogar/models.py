from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    es_administrador = models.BooleanField(default=False)
    es_usuario = models.BooleanField(default=True)