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
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from turismo import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.lista_experiencias, name="catalogo"),
    path("experiencia/<int:pk>/", views.detalle_experiencia, name="detalle"),
    # Rutas Integrante A (Reservas y Cuentas)
    path("experiencia/<int:pk>/reservar/", views.crear_reserva, name="crear_reserva"),
    path("mis-reservas/", views.mis_reservas, name="mis_reservas"),
    path("reserva/<int:pk>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    path("registro/", views.registro_usuario, name="registro"),
    path("login/", auth_views.LoginView.as_view(template_name="turismo/login.html"), name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("api/experiencias/", views.api_lista_experiencias, name="api_lista_experiencias"),
    path("api/experiencias/<int:pk>/", views.api_detalle_experiencia, name="api_detalle_experiencia"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)