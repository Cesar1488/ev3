from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# Create your models here.

def now():
    return timezone.now()
# Defino la hora como una funcion y luego solo la llamo :p


class Sala(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre de la Sala')
    capacidad = models.PositiveIntegerField(verbose_name='Capacidad Maxima')
    habilitada = models.BooleanField(default=True, verbose_name="Habilitada por Administrador")

    class Meta:
        ordering = ['nombre'] #orden default para las querysets
        verbose_name = 'Sala de Estudio' #nombre legible por humanos
        verbose_name_plural = 'Salas de Estudio' #nombre legible pero plural xd
    
    def __str__(self):
        estado_admin = 'Habilitada' if self.habilitada else 'Desahbilitada'
        return f'{self.nombre} (Cap: {self.capacidad}) - {estado_admin}'
    
    def reservas_activas(self):

        ahora = now()
        return self.reserva_set.filter(
            hora_comienzo__lte=ahora, 
            hora_termino__gt=ahora
            )
        #lte = less than or equal 
        #gt = greater than 
        
    def esta_disponible(self): # Es True si está disponible (True)
        if not self.habilitada: #si no está disponible
            return False #Que cambie de True a False
        return not self.reservas_activas().exists() #Devuelve True si no existen reservas activas
    
    #Si esta disponible = no tiene reservas activas
    #No disponible = tiene al menos una reserva activa

    esta_disponible.boolean = True 
    #Esto es solamente para que el admin pueda interactuar con la disponibilidad

class Reserva(models.Model):
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE, verbose_name='Sala Reservada')
    rut = models.CharField(max_length=20, verbose_name='RUT del Reservante')
    hora_comienzo = models.DateTimeField(verbose_name='Hora de Inicio') 
    hora_termino = models.DateTimeField(verbose_name='Hora de Termino')
    creada_en = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-hora_comienzo'] #Ordenará por hora de comienzo descendentemente
        verbose_name = 'Reserva de Sala'
        verbose_name_plural = 'Reservas de Salas'

    def __str__(self):
        inicio = self.hora_comienzo.strftime('%H:%M') #Mostrar el inicio como string
        termino = self.hora_termino.strftime('%H:%M')
        return f'Reserva {self.sala.nombre} por {self.rut} ({inicio} - {termino})' 
    
    def clean(self):

        if self.hora_termino is None or self.hora_comienzo is None:
            return 
        #Si alguno es None, salimos de esta validacion para evitar el TypeError
        # dejamos que el proceso continue        
        if self.hora_termino <= self.hora_comienzo:
            raise ValidationError(
                'La hora de termino debe ser posterior a la hora de comienzo, bucko'
            )



        # duracion maxima de 2 horas

        duracion = self.hora_termino - self.hora_comienzo
        if duracion > timedelta(hours=2):
            raise ValidationError({'hora_termino': _('La reserva no puede durar más de 2 horas')})




        #evitar superposicion o duplicacion de las reservas
        duplicacion = Reserva.objects.filter(
            sala = self.sala,
            hora_termino__gt = self.hora_comienzo,
            hora_comienzo__lt = self.hora_termino,
        ).exclude(pk=self.pk)


        if duplicacion.exists():
            raise ValidationError('La sala ya esta reservada en ese intervalo de tiempo especificado.')
        
    def esta_activa(self):
        ahora = now()
        return self.hora_comienzo <= ahora < self.hora_termino
    
    esta_activa.boolean = True