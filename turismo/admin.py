from django.contrib import admin
from .models import Categoria, Experiencia, Reserva


# Registro y personalización del modelo Categoría en el panel Django Admin
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    # Columnas visibles en el listado general
    list_display = ('id', 'nombre')
    # Barra de búsqueda por nombre de categoría
    search_fields = ('nombre',)


# Configuración administrativa para gestionar las experiencias turísticas
@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    # Incluye el método calculado 'cupos_disponibles' directamente como columna informativa
    list_display = ('nombre', 'ubicacion', 'fecha', 'precio', 'capacidad_maxima', 'cupos_disponibles', 'publicada')
    # Panel lateral derecho para filtrar rápidamente por publicación, categorías o fecha
    list_filter = ('publicada', 'categorias', 'fecha')
    search_fields = ('nombre', 'ubicacion')
    # Mejora la selección múltiple de categorías con un selector de dos columnas
    filter_horizontal = ('categorias',)


# Configuración administrativa para supervisar las reservas realizadas por los clientes
@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    # Muestra el cálculo dinámico 'costo_total' y el estado actual de cada reserva
    list_display = ('id', 'usuario', 'experiencia', 'cantidad_participantes', 'costo_total', 'estado', 'fecha_reserva')
    list_filter = ('estado', 'fecha_reserva')
    # Permite buscar usando doble guion bajo (__) para acceder a campos de modelos relacionados
    search_fields = ('usuario__username', 'experiencia__nombre')