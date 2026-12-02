from rest_framework import serializers
from .models import Categoria, Experiencia

# Serializa el modelo Categoria a JSON para la API
class CategoriaSerializer(serializers.ModelSerializer):
    # Configuración del serializador de categoría
    class Meta:
        # Modelo base a serializar
        model = Categoria
        # Campos incluidos en la respuesta JSON de cada categoría
        fields = ["id", "nombre"]


# Serializa el modelo Experiencia a JSON para la API
class ExperienciaSerializer(serializers.ModelSerializer):
    # Serializa las categorías asociadas como lista anidada de solo lectura
    categorias = CategoriaSerializer(many=True, read_only=True)
    # Expone la propiedad calculada de cupos disponibles como entero de solo lectura
    cupos_disponibles = serializers.IntegerField(read_only=True)

    # Configuración del serializador de experiencia
    class Meta:
        model = Experiencia
        # Campos públicos de la experiencia expuestos en el JSON (sin reservas ni datos personales)
        fields = [
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "duracion",
            "precio",
            "capacidad_maxima",
            "cupos_disponibles",
            "publicada",
            "categorias",
        ]