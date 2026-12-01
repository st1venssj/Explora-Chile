from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import Categoria, Experiencia
from .services import obtener_pronostico_14_dias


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
    }
    return render(request, "turismo/detalle.html", contexto)


# ==========================================
# INTEGRANTE A: Reservas y Perfil Cliente
# ==========================================