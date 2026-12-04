from django.contrib.auth import login as iniciar_sesion
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView
from rest_framework import permissions, viewsets

from .permissions import LecturaPublicaEscrituraStaff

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
    return render(request, 'encuestas/home.html')


# Vista personalizada para el error 404.
# Muestra una página cuando la dirección solicitada no existe.
def error_404(request, exception):
    return render(request, 'encuestas/404.html', status=404)


# Vista para las categorías de encuestas.
class CategoriaViewSet(viewsets.ModelViewSet):
    permission_classes = [LecturaPublicaEscrituraStaff]
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


# Vista para las encuestas.
class EncuestaViewSet(viewsets.ModelViewSet):
    permission_classes = [LecturaPublicaEscrituraStaff]
    queryset = Encuesta.objects.all()
    serializer_class = EncuestaSerializer


# Vista para las preguntas.
class PreguntaViewSet(viewsets.ModelViewSet):
    permission_classes = [LecturaPublicaEscrituraStaff]
    queryset = Pregunta.objects.all()
    serializer_class = PreguntaSerializer


# Vista para las opciones de respuesta.
class OpcionViewSet(viewsets.ModelViewSet):
    permission_classes = [LecturaPublicaEscrituraStaff]
    queryset = Opcion.objects.all()
    serializer_class = OpcionSerializer


class VistaPerfilUsuario(viewsets.ModelViewSet):
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaParticipacion(viewsets.ModelViewSet):
    queryset = Participacion.objects.all()
    serializer_class = ParticipacionSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaRespuesta(viewsets.ModelViewSet):
    queryset = Respuesta.objects.all()
    serializer_class = RespuestaSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaRespuestaOpcion(viewsets.ModelViewSet):
    queryset = RespuestaOpcion.objects.all()
    serializer_class = RespuestaOpcionSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaInvitacion(viewsets.ModelViewSet):
    queryset = Invitacion.objects.all()
    serializer_class = InvitacionSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaAuditoria(viewsets.ModelViewSet):
    queryset = Auditoria.objects.all()
    serializer_class = AuditoriaSerializer
    permission_classes = [permissions.IsAdminUser]


class VistaListaCategorias(ListView):
    model = Categoria
    template_name = "encuestas/categorias/lista.html"
    context_object_name = "categorias"
    ordering = ("nombre",)


class VistaCrearCategoria(CreateView):
    model = Categoria
    form_class = FormularioCategoria
    template_name = "encuestas/categorias/formulario.html"
    success_url = reverse_lazy("lista_categorias")
    extra_context = {"titulo": "Crear categoría"}


class VistaEditarCategoria(UpdateView):
    model = Categoria
    form_class = FormularioCategoria
    template_name = "encuestas/categorias/formulario.html"
    success_url = reverse_lazy("lista_categorias")
    extra_context = {"titulo": "Editar categoría"}


class VistaCambiarEstadoCategoria(UpdateView):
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
            PerfilUsuario.objects.create(
                usuario=usuario,
                telefono=formulario.cleaned_data["telefono"],
            )
        iniciar_sesion(request, usuario)
        return redirect("inicio")

    return render(request, "registration/registro.html", {"formulario": formulario})


def panel_gestion(request):
    enlaces = [(CATEGORIAS.nombre, CATEGORIAS.nombre_lista)]
    enlaces.extend((recurso.nombre, f"lista_{recurso.slug}") for recurso in RECURSOS)
    return render(request, "encuestas/gestion/panel.html", {"enlaces": enlaces})
