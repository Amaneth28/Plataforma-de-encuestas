from django.db.models import Q
from django.utils import timezone

from . import models


ADMINISTRADORES = "Administradores"
CREADORES = "Creadores de encuestas"
PARTICIPANTES = "Participantes"

RECURSOS_CREADOR = {
    models.Encuesta: "pk",
    models.Pregunta: "encuesta",
    models.Opcion: "pregunta__encuesta",
    models.Invitacion: "encuesta",
}
RESULTADOS = {
    models.Participacion: ("encuesta", "usuario"),
    models.Respuesta: ("participacion__encuesta", "participacion__usuario"),
    models.RespuestaOpcion: (
        "respuesta__participacion__encuesta", "respuesta__participacion__usuario",
    ),
}


def grupos_usuario(usuario):
    if not usuario.is_authenticated or not usuario.is_active:
        return set()
    return set(usuario.groups.values_list("name", flat=True))


def administra(usuario, grupos):
    return usuario.is_active and (usuario.is_superuser or ADMINISTRADORES in grupos)


def encuestas_disponibles(usuario, ahora=None):
    ahora = ahora or timezone.now()
    acceso = Q(privacidad=models.Encuesta.Privacidad.PUBLICA)
    if usuario.is_authenticated:
        invitadas = models.Invitacion.objects.filter(
            usuario=usuario,
            estado__in=(models.Invitacion.Estado.PENDIENTE, models.Invitacion.Estado.ACEPTADA),
        ).values("encuesta_id")
        acceso |= Q(pk__in=invitadas)
    return models.Encuesta.objects.filter(
        acceso,
        Q(fecha_inicio__isnull=True) | Q(fecha_inicio__lte=ahora),
        Q(fecha_cierre__isnull=True) | Q(fecha_cierre__gt=ahora),
        estado=models.Encuesta.Estado.PUBLICADA,
    )


def puede_operar(usuario, grupos, modelo, accion):
    if administra(usuario, grupos) or accion == "view":
        return True
    return CREADORES in grupos and modelo in RECURSOS_CREADOR


def limitar_registros(queryset, usuario, grupos, accion="view", api=False):
    modelo = queryset.model
    if administra(usuario, grupos) or modelo is models.Categoria:
        return queryset

    if modelo in RECURSOS_CREADOR:
        relacion = RECURSOS_CREADOR[modelo]
        acceso = Q(pk__in=[])
        if CREADORES in grupos:
            propias = models.Encuesta.objects.filter(creador=usuario)
            acceso |= Q(**{f"{relacion}__in": propias})
        if accion == "view":
            if modelo is models.Invitacion:
                if PARTICIPANTES in grupos:
                    acceso |= Q(usuario=usuario)
            elif PARTICIPANTES in grupos or api:
                acceso |= Q(**{f"{relacion}__in": encuestas_disponibles(usuario)})
        return queryset.filter(acceso)

    if modelo in RESULTADOS and accion == "view":
        encuesta, participante = RESULTADOS[modelo]
        acceso = Q(pk__in=[])
        if CREADORES in grupos:
            acceso |= Q(**{
                f"{encuesta}__creador": usuario,
                f"{encuesta}__anonima": False,
            })
        if PARTICIPANTES in grupos:
            acceso |= Q(**{participante: usuario})
        return queryset.filter(acceso).distinct()
    return queryset.none()


def limitar_relacion(queryset, usuario, grupos):
    if queryset.model in RECURSOS_CREADOR:
        return limitar_registros(queryset, usuario, grupos, accion="change")
    return queryset
