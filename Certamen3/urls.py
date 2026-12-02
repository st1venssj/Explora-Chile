"""
URL configuration for Certamen3 project.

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
"""
Mapa central de rutas URL del proyecto Explora Chile.
Conecta cada dirección web con su vista HTML, autenticación o endpoint de la API REST.
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from turismo import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Panel administrativo nativo de Django
    path('admin/', admin.site.urls),
    # Vistas públicas: catálogo con filtros y ficha detallada con pronóstico del clima
    path("", views.lista_experiencias, name="catalogo"),
    path("experiencia/<int:pk>/", views.detalle_experiencia, name="detalle"),
    # Gestión de reservas del cliente (protegidas con @login_required en views.py)
    path("experiencia/<int:pk>/reservar/", views.crear_reserva, name="crear_reserva"),
    path("mis-reservas/", views.mis_reservas, name="mis_reservas"),
    path("reserva/<int:pk>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    # Autenticación de usuarios: registro personalizado, login nativo de Django y cierre de sesión
    path("registro/", views.registro_usuario, name="registro"),
    path("login/", auth_views.LoginView.as_view(template_name="turismo/login.html"), name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    # Endpoints públicos de solo lectura (GET) de la API REST en formato JSON
    path("api/experiencias/", views.api_lista_experiencias, name="api_lista_experiencias"),
    path("api/experiencias/<int:pk>/", views.api_detalle_experiencia, name="api_detalle_experiencia"),
]

# Habilita la visualización de imágenes subidas en /media/ mientras DEBUG=True
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)