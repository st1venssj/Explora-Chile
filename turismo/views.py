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

# Vista principal del catalogo de experiencias publicadas
def lista_experiencias(request):
    # Obtiene solo experiencias publicadas ordenadas por fecha
    experiencias = Experiencia.objects.filter(publicada=True).order_by("fecha")
    # Obtiene todas las categorías ordenadas alfabeticamente
    categorias = Categoria.objects.all().order_by("nombre")

    # Filtros por GET
    busqueda = request.GET.get("q", "").strip()              # Lee y limpia el texto de búsqueda desde la query string
    categoria_id = request.GET.get("categoria", "").strip()  # Lee y limpia el ID de categoría filtrado
    fecha_desde = request.GET.get("fecha_desde", "").strip() 
    fecha_hasta = request.GET.get("fecha_hasta", "").strip() 
    precio_max = request.GET.get("precio_max", "").strip()

    # Aplica filtro de texto si se ingresó una búsqueda
    if busqueda:
        # Filtra experiencias que coincidan en cualquiera de estos campos
        experiencias = experiencias.filter(
            Q(nombre__icontains=busqueda)        # Busca coincidencias insensibles a mayúsculas en el nombre o en descripcion o en ubicacion
            | Q(descripcion__icontains=busqueda)
            | Q(ubicacion__icontains=busqueda)
        )

    # Verifica que el ID de categoría sea numérico
    if categoria_id.isdigit():
        experiencias = experiencias.filter(categorias__id=int(categoria_id)) # Filtra experiencias asociadas a esa categoría

    # Aplica filtro de fecha inicial si viene informada
    if fecha_desde:
        experiencias = experiencias.filter(fecha__gte=fecha_desde) # Filtra experiencias con fecha mayor o igual a fecha_desde

    if fecha_hasta:
        experiencias = experiencias.filter(fecha__lte=fecha_hasta)

    # Verifica que el precio maximo sea numerico
    if precio_max.isdigit():
        experiencias = experiencias.filter(precio__lte=int(precio_max)) # Filtra experiencias con precio menor o igual a precio_max

    # Evita duplicados cuando una experiencia pertenece a varias categorías
    experiencias = experiencias.distinct()

    # Adjuntar pronóstico del tiempo solo si cae dentro de los próximos 14 días, lista
    experiencias_con_clima = []
    for exp in experiencias:
        exp.clima = obtener_pronostico_14_dias(exp.latitud, exp.longitud, exp.fecha) # Adjunta el pronóstico (o None si está fuera de 14 días)
        experiencias_con_clima.append(exp) # Agrega la experiencia a la lista final

    # Diccionario de datos enviados al template del catálogo
    contexto = {
        "experiencias": experiencias_con_clima,  # Experiencias filtradas con su clima adjunto
        "categorias": categorias,                # Categorías para el selector de filtro
        "filtros": {                             # Valores actuales de los filtros para mantenerlos en el formulario
            "q": busqueda,
            "categoria": categoria_id,
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "precio_max": precio_max,
        },
    }
    # Renderiza la vista del catálogo con el contexto
    return render(request, "turismo/catalogo.html", contexto)


# Vista de detalle de una experiencia específica según su clave primaria (pk)
def detalle_experiencia(request, pk):
    # Busca la experiencia publicada o devuelve 404 si no existe/no está publicada
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True)
    # Consulta el pronóstico meteorológico si la experiencia está dentro de los próximos 14 días
    clima = obtener_pronostico_14_dias(
        # Pasa coordenadas y fecha de la experiencia
        experiencia.latitud, experiencia.longitud, experiencia.fecha
    )

    # Datos enviados al template de detalle
    contexto = {
        "experiencia": experiencia,   # Objeto de la experiencia consultada
        "clima": clima,               # Diccionario con pronóstico o None
        "hoy": timezone.localdate(),  # Fecha local actual para validaciones/visualización en la plantilla
    }
    return render(request, "turismo/detalle.html", contexto) # Renderiza el template de detalle


# ==========================================
# INTEGRANTE A: Reservas y Perfil Cliente
# ==========================================

@login_required  # Exige que el usuario haya iniciado sesión para crear una reserva
def crear_reserva(request, pk):  # Procesa la creación de una reserva para la experiencia pk
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True)  # Obtiene la experiencia publicada o retorna 404
    if experiencia.fecha < timezone.localdate():  # Impide reservar experiencias cuya fecha ya pasó
        messages.error(request, "No es posible realizar reservas para una experiencia ya pasada.")  # Muestra mensaje de error al usuario
        return redirect("detalle", pk=pk)  # Redirige de vuelta al detalle de la experiencia
    if request.method == "POST":  # Procesa el envío solo cuando la petición es POST
        cantidad_str = request.POST.get("cantidad_participantes", "0")  # Obtiene la cantidad ingresada en el formulario
        if not cantidad_str.isdigit() or int(cantidad_str) <= 0:  # Valida que sea un número entero positivo mayor que cero
            messages.error(request, "Debes ingresar una cantidad válida de participantes.")  # Informa cantidad inválida
            return redirect("detalle", pk=pk)  # Redirige al detalle sin crear reserva

        cantidad = int(cantidad_str)  # Convierte la cantidad validada a entero
        if cantidad > experiencia.cupos_disponibles():  # Verifica que alcancen los cupos disponibles
            messages.error(  # Prepara mensaje de error por falta de cupos
                request,
                f"No hay suficientes cupos. Solo quedan {experiencia.cupos_disponibles()} disponibles.",  # Indica cuantos cupos restan
            )
            return redirect("detalle", pk=pk)  # Redirige al detalle sin guardar reserva

        Reserva.objects.create(  # Crea y guarda el registro de reserva en la base de datos
            usuario=request.user,  # Asocia la reserva al usuario autenticado
            experiencia=experiencia,  # Asocia la reserva a la experiencia
            cantidad_participantes=cantidad,  # Guarda el numero de cupos reservados
        )
        messages.success(request, "¡Reserva realizada con éxito!")  # Muestra mensaje de confirmación
        return redirect("mis_reservas")  # Redirige al listado de reservas del usuario

    return redirect("detalle", pk=pk)  # Si no fue POST, vuelve al detalle de la experiencia


@login_required  # Requiere autenticacion para ver las reservas del usuario
def mis_reservas(request):  # Lista las reservas pertenecientes al usuario autenticado
    reservas = Reserva.objects.filter(usuario=request.user).select_related("experiencia").order_by("-fecha_reserva")  # Filtra por usuario, precarga experiencia y ordena de más reciente a mas antigua
    return render(request, "turismo/mis_reservas.html", {"reservas": reservas})  # Renderiza el template con las reservas del usuario


@login_required  # Requiere autenticacion para cancelar una reserva
def cancelar_reserva(request, pk):  # Cancela una reserva activa del usuario actual
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)  # Busca la reserva verificando que pertenezca al usuario autenticado (o 404)
    if request.method == "POST" and reserva.estado == "ACTIVA":  # Solo permite cancelar vía POST si la reserva está activa
        reserva.estado = "CANCELADA"  # Cambia el estado de la reserva a cancelada
        reserva.save()  # Guarda el cambio en la base de datos (liberando los cupos calculados)
        messages.success(request, "Reserva cancelada. Los cupos han sido liberados.")  # Notifica al usuario que los cupos quedaron disponibles
    return redirect("mis_reservas")  # Redirige a la vista de mis reservas


def registro_usuario(request):  # Vista para registrar una nueva cuenta de usuario
    if request.method == "POST":  # Si se envía el formulario de registro
        form = UserCreationForm(request.POST)  # Carga los datos POST en el formulario estandar de creacion de usuario de Django
        if form.is_valid():  # Verifica que los datos y contraseñas cumplan las validaciones
            usuario = form.save()  # Crea y guarda el nuevo usuario en la base de datos
            login(request, usuario)  # Inicia sesion automaticamente con la cuenta recién creada
            messages.success(request, f"¡Bienvenido, {usuario.username}! Tu cuenta fue creada.")  # Muestra mensaje de bienvenida
            return redirect("catalogo")  # Redirige al catalogo principal
    else:  # Si es petición GET
        form = UserCreationForm()  # Instancia un formulario vacio de registro
    return render(request, "turismo/registro.html", {"form": form})  # Renderiza la plantilla de registro


def cerrar_sesion(request):  # Cierra la sesion activa del usuario
    logout(request)  # Limpia la sesion del usuario en Django
    messages.info(request, "Has cerrado sesión.")  # Muestra mensaje informativo de cierre de sesión
    return redirect("catalogo")  # Redirige al catologo


# ======================
# INTEGRANTE B: API REST
# ======================

def solo_get_estricto(vista):  # Decorador que fuerza que la vista acepte unicamente metodo GET
    def wrapper(request, *args, **kwargs):  # Funcion envoltorio que intercepta la peticion antes de llegar a la vista
        if request.method != "GET":  # Si el metodo HTTP no es GET (POST, PUT, PATCH, DELETE, HEAD, OPTIONS, etc.)
            resp = JsonResponse(  # Construye una respuesta JSON de error
                {"detail": f'Method "{request.method}" not allowed.'},  # Mensaje indicando metodo no permitido
                status=405,  # Codigo HTTP 405 Method Not Allowed
            )
            resp["Allow"] = "GET"  # Informa en la cabecera Allow que solo se admite GET
            return resp  # Devuelve la respuesta 405 sin ejecutar la vista
        return vista(request, *args, **kwargs)  # Si es GET, ejecuta la vista normalmente
    return wrapper  # Retorna la función wrapper


@csrf_exempt  # Exime de validación CSRF al endpoint
@solo_get_estricto  # Restringe estrictamente a GET (retornando 405 en otros métodos)
@api_view(["GET"])  # Declara vista de Django REST Framework permitida solo para GET
def api_lista_experiencias(request):  # Endpoint REST que retorna el listado filtrado de experiencias publicadas
    queryset = Experiencia.objects.filter(publicada=True).prefetch_related("categorias")  # Base de consulta: solo publicadas y precargando categorías

    q = request.GET.get("q", "").strip()  # Parametro opcional de busqueda por texto
    categoria_id = request.GET.get("categoria", "").strip()  # Parametro opcional de ID de categoria
    fecha_desde = request.GET.get("fecha_desde", "").strip()  # Parametro opcional de fecha minima
    precio_max = request.GET.get("precio_max", "").strip()  # Parametro opcional de precio máximo

    if q:  # Si se envia parametro de busqueda q
        queryset = queryset.filter(  # Filtra por coincidencia en nombre, descripción o ubicación
            Q(nombre__icontains=q)
            | Q(descripcion__icontains=q)
            | Q(ubicacion__icontains=q)
        )
    if categoria_id.isdigit():  # Si categoria es un entero válido
        queryset = queryset.filter(categorias__id=int(categoria_id))  # Filtra experiencias de esa categoría
    if fecha_desde:  # Si se envía fecha_desde
        queryset = queryset.filter(fecha__gte=fecha_desde)  # Filtra experiencias desde esa fecha en adelante
    if precio_max.isdigit():  # Si precio_max es un entero valido
        queryset = queryset.filter(precio__lte=precio_max)  # Filtra experiencias con precio menor o igual a precio_max

    serializer = ExperienciaSerializer(  # Serializa el queryset resultante a estructura JSON
        queryset.distinct(), many=True, context={"request": request}  # Evita duplicados, indica que es una lista (many=True) y pasa el request para URLs completas de imagen
    )
    return Response(serializer.data, status=status.HTTP_200_OK)  # Retorna los datos serializados con estado HTTP 200 OK


@csrf_exempt  # Exime de validación CSRF al endpoint de detalle
@solo_get_estricto  # Restringe estrictamente a GET (retornando 405 en otros métodos)
@api_view(["GET"])  # Declara vista DRF de solo lectura (GET)
def api_detalle_experiencia(request, pk):  # Endpoint REST que retorna el detalle de una experiencia publicada por su pk
    try:  # Intenta recuperar la experiencia solicitada
        experiencia = Experiencia.objects.prefetch_related("categorias").get(  # Busca una unica experiencia precargando categorias
            pk=pk, publicada=True  # Exige que coincida el id/pk y que este publicada
        )
    except Experiencia.DoesNotExist:  # Si no existe o no esta publicada
        return Response(  # Retorna respuesta JSON de no encontrado
            {"detail": "Experiencia no encontrada o no publicada."},  # Detalle del error
            status=status.HTTP_404_NOT_FOUND,  # Estado HTTP 404 Not Found
        )

    serializer = ExperienciaSerializer(experiencia, context={"request": request}) # Serializa la experiencia encontrada incluyendo el request
    return Response(serializer.data, status=status.HTTP_200_OK)                   # Retorna la experiencia en JSON con estado HTTP 200 OK


