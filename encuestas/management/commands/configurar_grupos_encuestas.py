from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from encuestas import models
from encuestas.acceso import CREADORES, PARTICIPANTES, RECURSOS_CREADOR, RESULTADOS
from encuestas.permissions import permiso_modelo


class Command(BaseCommand):
    help = "Asigna los permisos de encuestas a los grupos Creadores y Participantes."

    @transaction.atomic
    def handle(self, *args, **options):
        repartos = {
            CREADORES: {
                **dict.fromkeys(RECURSOS_CREADOR, ("view", "add", "change", "delete")),
                **dict.fromkeys((models.Categoria, *RESULTADOS), ("view",)),
            },
            PARTICIPANTES: {
                **dict.fromkeys(
                    (models.Categoria, *RECURSOS_CREADOR), ("view",),
                ),
                **dict.fromkeys(RESULTADOS, ("view", "add")),
            },
        }
        permisos = {
            f"{permiso.content_type.app_label}.{permiso.codename}": permiso
            for permiso in Permission.objects.filter(
                content_type__app_label="encuestas",
            ).select_related("content_type")
        }
        for nombre, reparto in repartos.items():
            codigos = {permiso_modelo(modelo, accion) for modelo, acciones in reparto.items()
                       for accion in acciones}
            if faltantes := codigos - permisos.keys():
                raise CommandError(f"Faltan permisos de Django: {', '.join(sorted(faltantes))}")
            grupo, _ = Group.objects.get_or_create(name=nombre)
            grupo.permissions.set(permisos[codigo] for codigo in sorted(codigos))
            self.stdout.write(f"{nombre}: {grupo.permissions.count()} permisos")
