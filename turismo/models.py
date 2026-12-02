from django.db import models
# Importamos el modelo User nativo de Django para vincular las reservas a clientes registrados
from django.contrib.auth.models import User


# Modelo que representa las categorías temáticas de los tours (ej. Aventura, Cultura)
class Categoria(models.Model):
    # unique=True evita que se creen categorías duplicadas con el mismo nombre
    nombre = models.CharField(max_length=100, unique=True)

    # Representación legible del objeto en el panel administrativo y en las plantillas
    def __str__(self):
        return self.nombre


# Modelo principal que almacena la información de cada experiencia turística
class Experiencia(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    # Coordenadas geográficas utilizadas para consultar el pronóstico en la API externa (Open-Meteo)
    latitud = models.FloatField()
    longitud = models.FloatField()
    # Guarda las imágenes dentro de la carpeta 'media/experiencias/'
    imagen = models.ImageField(upload_to='experiencias/')
    fecha = models.DateField()
    duracion = models.CharField(max_length=50)
    # PositiveIntegerField impide ingresar precios o capacidades negativas
    precio = models.PositiveIntegerField()
    capacidad_maxima = models.PositiveIntegerField()
    # Permite ocultar experiencias en borrador o deshabilitarlas sin borrarlas de la BD
    publicada = models.BooleanField(default=True)
    # Relación muchos a muchos: una experiencia puede tener varias categorías y viceversa
    categorias = models.ManyToManyField(Categoria, related_name='experiencias')

    def __str__(self):
        return f"{self.nombre} - {self.fecha}"

    # Calcula en tiempo real los cupos libres restando solo las reservas con estado 'ACTIVA'
    # (si una reserva se cancela, sus cupos se liberan automáticamente)
    def cupos_disponibles(self):
        reservas_activas = self.reservas.filter(estado='ACTIVA')
        ocupados = sum(reserva.cantidad_participantes for reserva in reservas_activas)
        return self.capacidad_maxima - ocupados


# Modelo intermedio que registra la reserva de un usuario en una experiencia
class Reserva(models.Model):
    # Opciones controladas para el estado de la reserva
    ESTADOS = [
        ('ACTIVA', 'Activa'),
        ('CANCELADA', 'Cancelada'),
    ]
    # Claves foráneas con on_delete=CASCADE: si se borra el usuario o la experiencia, se limpian sus reservas
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservas')
    experiencia = models.ForeignKey(Experiencia, on_delete=models.CASCADE, related_name='reservas')
    cantidad_participantes = models.PositiveIntegerField()
    estado = models.CharField(max_length=15, choices=ESTADOS, default='ACTIVA')
    # Registra automáticamente la fecha y hora exacta en que se creó la reserva
    fecha_reserva = models.DateTimeField(auto_now_add=True)

    # Método dinámico que multiplica el precio unitario de la experiencia por la cantidad de personas
    def costo_total(self):
        return self.experiencia.precio * self.cantidad_participantes

    def __str__(self):
        return f"Reserva de {self.usuario.username} - {self.experiencia.nombre}"