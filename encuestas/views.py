from functools import cached_property

from django.contrib.auth import login as iniciar_sesion
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .acceso import PARTICIPANTES, administra, encuestas_disponibles, grupos_usuario, limitar_registros
from .participar import FormularioResponder, puede_responder
from .permissions import AccesoGestionMixin, PermisosModeloAPI, permiso_modelo

from .forms import FormularioCategoria, FormularioEstadoCategoria, FormularioRegistro
from .gestion import CATEGORIAS, RECURSOS
from .models import Categoria
from .models import Encuesta
from .models import Pregunta
from .models import Opcion
from .models import Auditoria
from .models import Invitacion
from .models import Participacion
from .models import PerfilUsuario
from .models import Respuesta
from .models import RespuestaOpcion

from .serializer import CategoriaSerializer
from .serializer import EncuestaSerializer
from .serializer import PreguntaSerializer
from .serializer import OpcionSerializer
from .serializer import AuditoriaSerializer
from .serializer import InvitacionSerializer
from .serializer import ParticipacionSerializer
from .serializer import PerfilUsuarioSerializer
from .serializer import RespuestaSerializer
from .serializer import RespuestaOpcionSerializer


# Vista principal de la aplicación.
# Carga home.html cuando el usuario entra a la página principal.
def inicio(request):
    mensaje_bienvenida = request.session.pop('mensaje_bienvenida', None)
    return render(request, 'encuestas/home.html', {'mensaje_bienvenida': mensaje_bienvenida})


# Vista personalizada para el error 404.
# Muestra una página cuando la dirección solicitada no existe.
def error_404(request, exception):
    return render(request, 'encuestas/404.html', status=404)


class VistaModeloAPI(viewsets.ModelViewSet):
    permission_classes = [PermisosModeloAPI]
    lectura_publica = False
    acciones = {
        "create": "add", "update": "change", "partial_update": "change", "destroy": "delete",
    }

    @cached_property
    def grupos(self):
        return grupos_usuario(self.request.user)

    def get_queryset(self):
        return limitar_registros(
            super().get_queryset(), self.request.user, self.grupos,
            self.acciones.get(self.action, "view"), api=True,
        )


# Vista para las categorías de encuestas.
class CategoriaViewSet(VistaModeloAPI):
    lectura_publica = True
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


# Vista para las encuestas.
class EncuestaViewSet(VistaModeloAPI):
    lectura_publica = True
    queryset = Encuesta.objects.all()
    serializer_class = EncuestaSerializer

    def perform_create(self, serializer):
        if administra(self.request.user, self.grupos):
            serializer.save()
        else:
            serializer.save(creador=self.request.user)

    @action(detail=True, methods=["post"])
    def responder(self, request, pk=None):
        encuesta = get_object_or_404(encuestas_disponibles(request.user), pk=pk)
        if not hasattr(request.data, "items"):
            return Response({"detail": "Envía las respuestas por ID de pregunta."}, status=400)
        datos = QueryDict(mutable=True)
        for clave, valor in request.data.items():
            valores = request.data.getlist(clave) if hasattr(request.data, "getlist") else valor
            datos.setlist(clave, valores if isinstance(valores, list) else [valores])
        formulario = FormularioResponder(encuesta, datos)
        if formulario.is_valid():
            try:
                participacion = formulario.guardar(encuesta, request.user)
            except ValidationError as error:
                formulario.add_error(None, error)
            else:
                return Response(ParticipacionSerializer(participacion).data, status=status.HTTP_201_CREATED)
        return Response(formulario.errors.get_json_data(), status=status.HTTP_400_BAD_REQUEST)


# Vista para las preguntas.
class PreguntaViewSet(VistaModeloAPI):
    lectura_publica = True
    queryset = Pregunta.objects.all()
    serializer_class = PreguntaSerializer


# Vista para las opciones de respuesta.
class OpcionViewSet(VistaModeloAPI):
    lectura_publica = True
    queryset = Opcion.objects.all()
    serializer_class = OpcionSerializer


class VistaPerfilUsuario(VistaModeloAPI):
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer


class VistaParticipacion(VistaModeloAPI):
    queryset = Participacion.objects.all()
    serializer_class = ParticipacionSerializer


class VistaRespuesta(VistaModeloAPI):
    queryset = Respuesta.objects.all()
    serializer_class = RespuestaSerializer


class VistaRespuestaOpcion(VistaModeloAPI):
    queryset = RespuestaOpcion.objects.all()
    serializer_class = RespuestaOpcionSerializer


class VistaInvitacion(VistaModeloAPI):
    queryset = Invitacion.objects.all()
    serializer_class = InvitacionSerializer


class VistaAuditoria(VistaModeloAPI):
    queryset = Auditoria.objects.all()
    serializer_class = AuditoriaSerializer


class VistaListaCategorias(AccesoGestionMixin, ListView):
    model = Categoria
    template_name = "encuestas/categorias/lista.html"
    context_object_name = "categorias"
    ordering = ("nombre",)


class VistaCrearCategoria(AccesoGestionMixin, CreateView):
    accion_permiso = "add"
    model = Categoria
    form_class = FormularioCategoria
    template_name = "encuestas/categorias/formulario.html"
    success_url = reverse_lazy("lista_categorias")
    extra_context = {"titulo": "Crear categoría"}


class VistaEditarCategoria(AccesoGestionMixin, UpdateView):
    accion_permiso = "change"
    model = Categoria
    form_class = FormularioCategoria
    template_name = "encuestas/categorias/formulario.html"
    success_url = reverse_lazy("lista_categorias")
    extra_context = {"titulo": "Editar categoría"}


class VistaCambiarEstadoCategoria(AccesoGestionMixin, UpdateView):
    accion_permiso = "change"
    model = Categoria
    form_class = FormularioEstadoCategoria
    template_name = "encuestas/categorias/formulario.html"
    success_url = reverse_lazy("lista_categorias")
    extra_context = {"titulo": "Cambiar estado de categoría"}
    http_method_names = ["post"]


def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    formulario = FormularioRegistro(request.POST if request.method == "POST" else None)
    if request.method == "POST" and formulario.is_valid():
        with transaction.atomic():
            usuario = formulario.save()
            grupo, _ = Group.objects.get_or_create(name=PARTICIPANTES)
            usuario.groups.add(grupo)
            PerfilUsuario.objects.create(
                usuario=usuario,
                telefono=formulario.cleaned_data["telefono"],
            )
        iniciar_sesion(request, usuario)
        return redirect("inicio")

    return render(request, "registration/registro.html", {"formulario": formulario})


@login_required
def panel_gestion(request):
    enlaces = [
        (recurso.nombre, recurso.nombre_lista or f"lista_{recurso.slug}")
        for recurso in (CATEGORIAS, *RECURSOS)
        if request.user.has_perm(permiso_modelo(recurso.modelo, "view"))
    ]
    if request.user.has_perm("auth.view_group"):
        enlaces.append(("Grupos", "lista_grupos"))
    elif request.user.has_perm("auth.add_group"):
        enlaces.append(("Crear grupo", "crear_grupo"))
    if not enlaces:
        raise PermissionDenied
    return render(request, "encuestas/gestion/panel.html", {"enlaces": enlaces})


@login_required
def responder_encuesta(request, pk):
    if not puede_responder(request.user):
        raise PermissionDenied
    encuesta = get_object_or_404(encuestas_disponibles(request.user), pk=pk)
    formulario = FormularioResponder(encuesta, request.POST if request.method == "POST" else None)
    if request.method == "POST" and formulario.is_valid():
        try:
            participacion = formulario.guardar(encuesta, request.user)
        except ValidationError as error:
            formulario.add_error(None, error)
        else:
            return redirect("detalle_participaciones", pk=participacion.pk)
    return render(request, "encuestas/responder.html", {"encuesta": encuesta, "formulario": formulario})
