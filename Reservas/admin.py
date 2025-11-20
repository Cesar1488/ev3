from django.contrib import admin
from .models import Sala, Reserva

# Register your models here.
@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = (
        'nombre',
        'capacidad',
        'habilitada',
        'esta_disponible_display')
    
    list_filter = (
        'habilitada',
        'capacidad')
    
    search_fields = (
        'nombre',)
    
    list_editable = (
        'habilitada',) #esto permite al admin habilitar o no la sala

    def esta_disponible_display(self,obj):
        return obj.esta_disponible()
    esta_disponible_display.boolean = True
    esta_disponible_display.short_description = 'Actualmente Disponible'


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = (
        'sala', 
        'rut', 
        'hora_comienzo', 
        'hora_termino', 
        'esta_activa_display'
        )
    
    list_filter = ('sala',)
    search_fields = ('rut',
                     'sala__nombre'
                     )
    
    readonly_fields = ('creada_en',)

    fields = (
        'sala',
        'rut',
        'hora_comienzo',
        'hora_termino',
        'creada_en'
        )

    @admin.display(boolean=True, description='Reserva Activa')
    def esta_activa_display(self, obj):
        return obj.esta_activa()