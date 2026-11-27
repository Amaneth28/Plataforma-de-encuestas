from django.urls import path, include
from rest_framework import routers
from encuestas import views

enrutador = routers.DefaultRouter()

enrutador.register(r'categorias', views.CategoriaViewSet)
enrutador.register(r'encuestas', views.EncuestaViewSet)
enrutador.register(r'preguntas', views.PreguntaViewSet)
enrutador.register(r'opciones', views.OpcionViewSet)
enrutador.register(r'perfiles', views.VistaPerfilUsuario)
enrutador.register(r'participaciones', views.VistaParticipacion)
enrutador.register(r'respuestas', views.VistaRespuesta)
enrutador.register(r'respuestas-opciones', views.VistaRespuestaOpcion)
enrutador.register(r'invitaciones', views.VistaInvitacion)
enrutador.register(r'auditorias', views.VistaAuditoria)

urlpatterns = [
    path('', include(enrutador.urls))
]
