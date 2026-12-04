from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.AutoField(primary_key=True)

    class Meta(AbstractUser.Meta):
        db_table = 'auth_user'
