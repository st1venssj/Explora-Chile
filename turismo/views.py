from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .models import Categoria, Experiencia, Reserva
from .services import obtener_pronostico_14_dias
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import ExperienciaSerializer
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone


# ==========================================
# INTEGRANTE B: Catálogo, Detalle y Clima
# ==========================================

def lista_experiencias(request):
    experiencias = Experiencia.objects.filter(publicada=True).order_by("fecha")
    categorias = Categoria.objects.all().order_by("nombre")

    # Filtros por GET
    busqueda = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()
    fecha_desde = request.GET.get("fecha_desde", "").strip()
    fecha_hasta = request.GET.get("fecha_hasta", "").strip()
    precio_max = request.GET.get("precio_max", "").strip()

    if busqueda:
        experiencias = experiencias.filter(
            Q(nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
            | Q(ubicacion__icontains=busqueda)
        )

    if categoria_id.isdigit():
        experiencias = experiencias.filter(categorias__id=int(categoria_id))

    if fecha_desde:
        experiencias = experiencias.filter(fecha__gte=fecha_desde)

    if fecha_hasta:
        experiencias = experiencias.filter(fecha__lte=fecha_hasta)

    if precio_max.isdigit():
        experiencias = experiencias.filter(precio__lte=int(precio_max))

    experiencias = experiencias.distinct()

    # Adjuntar pronóstico del tiempo solo si cae dentro de los próximos 14 días
    experiencias_con_clima = []
    for exp in experiencias:
        exp.clima = obtener_pronostico_14_dias(exp.latitud, exp.longitud, exp.fecha)
        experiencias_con_clima.append(exp)

    contexto = {
        "experiencias": experiencias_con_clima,
        "categorias": categorias,
        "filtros": {
            "q": busqueda,
            "categoria": categoria_id,
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "precio_max": precio_max,
        },
    }
    return render(request, "turismo/catalogo.html", contexto)


def detalle_experiencia(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True)
    clima = obtener_pronostico_14_dias(
        experiencia.latitud, experiencia.longitud, experiencia.fecha
    )

    contexto = {
        "experiencia": experiencia,
        "clima": clima,
        "hoy": timezone.localdate(),
    }
    return render(request, "turismo/detalle.html", contexto)


# ==========================================
# INTEGRANTE A: Reservas y Perfil Cliente
# ==========================================

@login_required
def crear_reserva(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True)
    if experiencia.fecha < timezone.localdate():
        messages.error(request, "No es posible realizar reservas para una experiencia ya pasada.")
        return redirect("detalle", pk=pk)
    if request.method == "POST":
        cantidad_str = request.POST.get("cantidad_participantes", "0")
        if not cantidad_str.isdigit() or int(cantidad_str) <= 0:
            messages.error(request, "Debes ingresar una cantidad válida de participantes.")
            return redirect("detalle", pk=pk)

        cantidad = int(cantidad_str)
        if cantidad > experiencia.cupos_disponibles():
            messages.error(
                request,
                f"No hay suficientes cupos. Solo quedan {experiencia.cupos_disponibles()} disponibles.",
            )
            return redirect("detalle", pk=pk)

        Reserva.objects.create(
            usuario=request.user,
            experiencia=experiencia,
            cantidad_participantes=cantidad,
        )
        messages.success(request, "¡Reserva realizada con éxito!")
        return redirect("mis_reservas")

    return redirect("detalle", pk=pk)


@login_required
def mis_reservas(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related("experiencia").order_by("-fecha_reserva")
    return render(request, "turismo/mis_reservas.html", {"reservas": reservas})


@login_required
def cancelar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)
    if request.method == "POST" and reserva.estado == "ACTIVA":
        reserva.estado = "CANCELADA"
        reserva.save()
        messages.success(request, "Reserva cancelada. Los cupos han sido liberados.")
    return redirect("mis_reservas")


def registro_usuario(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f"¡Bienvenido, {usuario.username}! Tu cuenta fue creada.")
            return redirect("catalogo")
    else:
        form = UserCreationForm()
    return render(request, "turismo/registro.html", {"form": form})


def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Has cerrado sesión.")
    return redirect("catalogo")


# ======================
# INTEGRANTE B: API REST
# ======================

def solo_get_estricto(vista):
    def wrapper(request, *args, **kwargs):
        if request.method != "GET":
            resp = JsonResponse(
                {"detail": f'Method "{request.method}" not allowed.'},
                status=405,
            )
            resp["Allow"] = "GET"
            return resp
        return vista(request, *args, **kwargs)
    return wrapper

@csrf_exempt
@solo_get_estricto
@api_view(["GET"])
def api_lista_experiencias(request):
    queryset = Experiencia.objects.filter(publicada=True).prefetch_related("categorias")

    q = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()
    fecha_desde = request.GET.get("fecha_desde", "").strip()
    precio_max = request.GET.get("precio_max", "").strip()

    if q:
        queryset = queryset.filter(
            Q(nombre__icontains=q)
            | Q(descripcion__icontains=q)
            | Q(ubicacion__icontains=q)
        )
    if categoria_id.isdigit():
        queryset = queryset.filter(categorias__id=int(categoria_id)) 
    if fecha_desde:
        queryset = queryset.filter(fecha__gte=fecha_desde)
    if precio_max.isdigit():
        queryset = queryset.filter(precio__lte=precio_max)   

    serializer = ExperienciaSerializer(
        queryset.distinct(), many=True, context={"request": request}
    )
    return Response(serializer.data, status=status.HTTP_200_OK)

@csrf_exempt
@solo_get_estricto
@api_view(["GET"])
def api_detalle_experiencia(request, pk):
    try:
        experiencia = Experiencia.objects.prefetch_related("categorias").get(
            pk=pk, publicada=True
        )
    except Experiencia.DoesNotExist:
        return Response(
            {"detail": "Experiencia no encontrada o no publicada."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = ExperienciaSerializer(experiencia, context={"request": request})
    return Response(serializer.data, status=status.HTTP_200_OK)


