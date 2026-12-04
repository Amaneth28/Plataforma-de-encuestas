from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from encuestas.models import PerfilUsuario

from .models import User


class PerfilUsuarioInline(admin.StackedInline):
    model = PerfilUsuario
    can_delete = False


@admin.register(User)
class AdministradorUsuario(UserAdmin):
    inlines = (PerfilUsuarioInline,)
