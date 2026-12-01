from django.contrib import admin
from .models import Categoria, Experiencia, Reserva

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)

@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ubicacion', 'fecha', 'precio', 'capacidad_maxima', 'cupos_disponibles', 'publicada')
    list_filter = ('publicada', 'categorias', 'fecha')
    search_fields = ('nombre', 'ubicacion')
    filter_horizontal = ('categorias',)

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'experiencia', 'cantidad_participantes', 'costo_total', 'estado', 'fecha_reserva')
    list_filter = ('estado', 'fecha_reserva')
    search_fields = ('usuario__username', 'experiencia__nombre')