from django.contrib import admin

from .models import (
    Auditoria,
    Categoria,
    Encuesta,
    Invitacion,
    Opcion,
    Participacion,
    PerfilUsuario,
    Pregunta,
    Respuesta,
    RespuestaOpcion,
)


admin.site.register([
    Auditoria,
    Categoria,
    Encuesta,
    Invitacion,
    Opcion,
    Participacion,
    PerfilUsuario,
    Pregunta,
    Respuesta,
    RespuestaOpcion,
])
