from django.contrib.admin.views.decorators import staff_member_required
from django.urls import path, include
from rest_framework import routers
from encuestas import views
from .gestion import CATEGORIAS, RECURSOS, rutas_recurso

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

proteger_gestion = staff_member_required(login_url="login")

urlpatterns = [
    path('gestion/', proteger_gestion(views.panel_gestion), name='gestion'),
    path('registro/', views.registro, name='registro'),
    path('api/', include(enrutador.urls)),
    path('categorias/', staff_member_required(views.VistaListaCategorias.as_view(), login_url='login'), name='lista_categorias'),
    path('categorias/crear/', staff_member_required(views.VistaCrearCategoria.as_view(), login_url='login'), name='crear_categoria'),
    path('categorias/<int:pk>/editar/', staff_member_required(views.VistaEditarCategoria.as_view(), login_url='login'), name='editar_categoria'),
    path('categorias/<int:pk>/estado/', staff_member_required(views.VistaCambiarEstadoCategoria.as_view(), login_url='login'), name='cambiar_estado_categoria'),
]

for recurso in (CATEGORIAS, *RECURSOS):
    urlpatterns.extend(rutas_recurso(recurso, proteger_gestion))
