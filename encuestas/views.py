from django.shortcuts import render
from rest_framework import permissions, viewsets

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
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


# Vista para las encuestas.
class EncuestaViewSet(viewsets.ModelViewSet):
    queryset = Encuesta.objects.all()
    serializer_class = EncuestaSerializer


# Vista para las preguntas.
class PreguntaViewSet(viewsets.ModelViewSet):
    queryset = Pregunta.objects.all()
    serializer_class = PreguntaSerializer


# Vista para las opciones de respuesta.
class OpcionViewSet(viewsets.ModelViewSet):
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
