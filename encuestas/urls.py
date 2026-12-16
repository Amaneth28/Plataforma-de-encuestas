from django.urls import path, include
from rest_framework import routers
from encuestas import grupos, views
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

urlpatterns = [
    path("encuestas/<int:pk>/responder/", views.responder_encuesta, name="responder_encuesta"),
    path('gestion/', views.panel_gestion, name='gestion'),
    path('gestion/grupos/', grupos.ListadoGrupos.as_view(), name='lista_grupos'),
    path('gestion/grupos/crear/', grupos.CrearGrupo.as_view(), name='crear_grupo'),
    path('gestion/grupos/<int:pk>/editar/', grupos.EditarGrupo.as_view(), name='editar_grupo'),
    path('gestion/grupos/<int:pk>/eliminar/', grupos.EliminarGrupo.as_view(), name='eliminar_grupo'),
    path('registro/', views.registro, name='registro'),
    path('api/', include(enrutador.urls)),
    path('categorias/', views.VistaListaCategorias.as_view(), name='lista_categorias'),
    path('categorias/crear/', views.VistaCrearCategoria.as_view(), name='crear_categoria'),
    path('categorias/<int:pk>/editar/', views.VistaEditarCategoria.as_view(), name='editar_categoria'),
    path('categorias/<int:pk>/estado/', views.VistaCambiarEstadoCategoria.as_view(), name='cambiar_estado_categoria'),
]

for recurso in (CATEGORIAS, *RECURSOS):
    urlpatterns.extend(rutas_recurso(recurso))
