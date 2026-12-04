"""
URL configuration for proyecto_django project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as vistas_autenticacion
from django.urls import path, include
from encuestas import views

urlpatterns = [
    # Ruta para acceder al panel de administración de Django.
    path('admin/', admin.site.urls),
    path('login/', vistas_autenticacion.LoginView.as_view(), name='login'),
    path('logout/', vistas_autenticacion.LogoutView.as_view(), name='logout'),
    path('accounts/', include('django.contrib.auth.urls')),
    
    # Ruta principal del sitio.
    # Cuando se entra a http://127.0.0.1:8000/
    # Django ejecuta la función inicio de views.py.
    path('', views.inicio, name='inicio'),
    path('', include('encuestas.urls')),
]

# Indica a Django qué vista debe utilizar cuando ocurre un error 404. esto lo fuersa ... funcionaria igual sin el
handler404 = 'encuestas.views.error_404' 