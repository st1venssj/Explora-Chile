from django.db import models
from django.contrib.auth.models import User

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre

class Experiencia(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    latitud = models.FloatField()
    longitud = models.FloatField()
    imagen = models.ImageField(upload_to='experiencias/')
    fecha = models.DateField()
    duracion = models.CharField(max_length=50)
    precio = models.PositiveIntegerField()
    capacidad_maxima = models.PositiveIntegerField()
    publicada = models.BooleanField(default=True)
    categorias = models.ManyToManyField(Categoria, related_name='experiencias')

    def __str__(self):
        return f"{self.nombre} - {self.fecha}"

    def cupos_disponibles(self):
        reservas_activas = self.reservas.filter(estado='ACTIVA')
        ocupados = sum(reserva.cantidad_participantes for reserva in reservas_activas)
        return self.capacidad_maxima - ocupados

class Reserva(models.Model):
    ESTADOS = [
        ('ACTIVA', 'Activa'),
        ('CANCELADA', 'Cancelada'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservas')
    experiencia = models.ForeignKey(Experiencia, on_delete=models.CASCADE, related_name='reservas')
    cantidad_participantes = models.PositiveIntegerField()
    estado = models.CharField(max_length=15, choices=ESTADOS, default='ACTIVA')
    fecha_reserva = models.DateTimeField(auto_now_add=True)

    def costo_total(self):
        return self.experiencia.precio * self.cantidad_participantes

    def __str__(self):
        return f"Reserva de {self.usuario.username} - {self.experiencia.nombre}"