from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError, RestrictedError
from django.urls import path, reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from . import forms, models
from .acceso import administra, encuestas_disponibles, limitar_registros, limitar_relacion, puede_operar
from .participar import puede_responder
from .permissions import AccesoGestionMixin, permiso_modelo


@dataclass(frozen=True)
class Recurso:
    slug: str
    nombre: str
    modelo: type
    campos: tuple[str, ...]
    formulario: type | None = None
    nombre_lista: str | None = None
    relaciones: tuple[str, ...] = ()
    aviso_eliminacion: str = ""


CATEGORIAS = Recurso(
    "categorias", "Categorías", models.Categoria,
    ("nombre", "descripcion", "activa"), forms.FormularioCategoria, "lista_categorias",
    aviso_eliminacion="Las encuestas de esta categoría quedarán sin categoría.",
)

RECURSOS = (
    Recurso("encuestas", "Encuestas", models.Encuesta,
            ("titulo", "descripcion", "creador", "categoria", "estado", "privacidad",
             "anonima", "fecha_inicio", "fecha_cierre"), forms.FormularioEncuesta,
            aviso_eliminacion="También se eliminarán las preguntas, opciones, invitaciones, participaciones y respuestas asociadas."),
    Recurso("preguntas", "Preguntas", models.Pregunta,
            ("encuesta", "texto", "tipo", "obligatoria", "orden"), forms.FormularioPregunta,
            relaciones=("encuesta",),
            aviso_eliminacion="También se eliminarán sus opciones y respuestas."),
    Recurso("opciones", "Opciones", models.Opcion,
            ("pregunta", "texto", "valor", "orden"), forms.FormularioOpcion,
            relaciones=("pregunta",),
            aviso_eliminacion="También se eliminarán las selecciones de esta opción."),
    Recurso("invitaciones", "Invitaciones", models.Invitacion,
            ("encuesta", "usuario", "estado", "fecha_envio", "fecha_uso"),
            forms.FormularioInvitacion, relaciones=("encuesta", "usuario")),
    Recurso("participaciones", "Participaciones", models.Participacion,
            ("encuesta", "usuario", "estado", "completada", "fecha_inicio", "fecha_fin"),
            forms.FormularioParticipacion, relaciones=("encuesta",),
            aviso_eliminacion="También se eliminarán las respuestas asociadas."),
    Recurso("respuestas", "Respuestas", models.Respuesta,
            ("participacion", "pregunta", "respuesta_texto", "respuesta_numero",
             "respuesta_booleano", "fecha_respuesta"), forms.FormularioRespuesta,
            relaciones=("pregunta",),
            aviso_eliminacion="También se eliminarán las opciones seleccionadas."),
    Recurso("respuestas-opciones", "Opciones seleccionadas", models.RespuestaOpcion,
            ("respuesta", "opcion"), forms.FormularioRespuestaOpcion,
            relaciones=("respuesta__pregunta", "opcion")),
    Recurso("perfiles", "Perfiles de usuario", models.PerfilUsuario,
            ("usuario", "rol", "telefono"), forms.FormularioPerfil, relaciones=("usuario",)),
    Recurso("auditorias", "Auditorías", models.Auditoria,
            ("accion", "descripcion", "usuario", "encuesta", "ip_origen", "fecha_evento")),
)


class GestionRecurso(AccesoGestionMixin):
    recurso = None

    def get_queryset(self):
        queryset = limitar_registros(
            super().get_queryset(), self.request.user, self.grupos, self.accion_permiso,
        )
        return queryset.select_related(*self.recurso.relaciones) if self.recurso.relaciones else queryset

    def get_form(self, form_class=None):
        formulario = super().get_form(form_class)
        usuario = self.request.user
        if not administra(usuario, self.grupos):
            if self.model is models.Encuesta:
                formulario.fields.pop("creador")
                formulario.instance.creador = usuario
                if formulario.instance.pk and formulario.instance.anonima:
                    formulario.fields["anonima"].disabled = True
            for campo in formulario.fields.values():
                if hasattr(campo, "queryset"):
                    campo.queryset = limitar_relacion(campo.queryset, usuario, self.grupos)
        return formulario

    def permite_accion(self, accion):
        usuario = self.request.user
        return usuario.has_perm(permiso_modelo(self.model, accion)) and puede_operar(
            usuario, self.grupos, self.model, accion,
        )

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        recurso = self.recurso
        contexto["recurso"] = recurso
        contexto["ruta_lista"] = reverse(recurso.nombre_lista or f"lista_{recurso.slug}")
        if (
            recurso.formulario
            and recurso is not CATEGORIAS
            and self.permite_accion("add")
        ):
            contexto["ruta_crear"] = reverse(f"crear_{recurso.slug}")
        contexto["nombre_detalle"] = f"detalle_{recurso.slug}"
        if recurso.formulario and self.permite_accion("change"):
            contexto["nombre_editar"] = (
                "editar_categoria" if recurso is CATEGORIAS else f"editar_{recurso.slug}"
            )
        if recurso.formulario and self.permite_accion("delete"):
            contexto["nombre_eliminar"] = f"eliminar_{recurso.slug}"
        return contexto

    def get_success_url(self):
        return reverse(self.recurso.nombre_lista or f"lista_{self.recurso.slug}")


class ListaRecurso(GestionRecurso, ListView):
    template_name = "encuestas/gestion/lista.html"

    def get_queryset(self):
        return super().get_queryset().order_by("pk")


class DetalleRecurso(GestionRecurso, DetailView):
    template_name = "encuestas/gestion/detalle.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        datos = []
        for nombre in self.recurso.campos:
            campo = self.object._meta.get_field(nombre)
            mostrar = getattr(self.object, f"get_{nombre}_display", None)
            valor = mostrar() if mostrar else getattr(self.object, nombre)
            if isinstance(valor, bool):
                valor = "Sí" if valor else "No"
            datos.append((campo.verbose_name, valor))
        if self.model is models.Encuesta:
            usuario = self.request.user
            if self.object.creador_id == usuario.pk or administra(usuario, self.grupos):
                contexto["completadas"] = self.object.participaciones.filter(completada=True).count()
            contexto["puede_responder"] = (
                puede_responder(usuario)
                and encuestas_disponibles(usuario).filter(pk=self.object.pk).exists()
                and not self.object.participaciones.filter(usuario=usuario, completada=True).exists()
            )
        for accion, variable in (("change", "nombre_editar"), ("delete", "nombre_eliminar")):
            if variable in contexto and not limitar_registros(
                self.model.objects.filter(pk=self.object.pk),
                self.request.user, self.grupos, accion,
            ).exists():
                contexto.pop(variable)
        contexto["datos"] = datos
        return contexto


class CrearRecurso(GestionRecurso, CreateView):
    accion_permiso = "add"
    template_name = "encuestas/gestion/formulario.html"


class EditarRecurso(GestionRecurso, UpdateView):
    accion_permiso = "change"
    template_name = "encuestas/gestion/formulario.html"


class EliminarRecurso(GestionRecurso, DeleteView):
    accion_permiso = "delete"
    template_name = "encuestas/gestion/confirmar_eliminacion.html"
    http_method_names = ["get", "post", "head", "options"]

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except (ProtectedError, RestrictedError):
            form.add_error(None, ValidationError(
                "El registro está relacionado con otros datos que impiden eliminarlo."
            ))
            return self.form_invalid(form)


def rutas_recurso(recurso):
    opciones = {"recurso": recurso, "model": recurso.modelo}
    slug = recurso.slug
    rutas = [
        path(f"{slug}/<int:pk>/", DetalleRecurso.as_view(**opciones), name=f"detalle_{slug}"),
    ]
    if recurso is not CATEGORIAS:
        rutas.append(path(f"{slug}/", ListaRecurso.as_view(**opciones), name=f"lista_{slug}"))
    if recurso.formulario:
        rutas.append(path(f"{slug}/<int:pk>/eliminar/", EliminarRecurso.as_view(**opciones), name=f"eliminar_{slug}"))
        if recurso is not CATEGORIAS:
            opciones_form = {**opciones, "form_class": recurso.formulario}
            rutas.extend((
                path(f"{slug}/crear/", CrearRecurso.as_view(**opciones_form), name=f"crear_{slug}"),
                path(f"{slug}/<int:pk>/editar/", EditarRecurso.as_view(**opciones_form), name=f"editar_{slug}"),
            ))
    return rutas
