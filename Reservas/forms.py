from django import forms
from .models import Reserva, Sala
from django.utils import timezone
from datetime import timedelta

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['sala', 'rut'] #no queremos la hora de comienzo ni termino dentro del formulario
        widgets = {
            'rut':forms.TextInput(attrs={'placeholder': 'Ej: 12345678-k'}),
            'hora_comienzo':forms.HiddenInput,
            'hora_termino':forms.HiddenInput,
        }

    def clean(self):
        cleaned_data = super().clean()
        sala = cleaned_data.get('sala')
        rut = cleaned_data.get('rut')


        if not sala: #debeeria occurir si el usuario manipula el formulario
            self.add_error('sala','Debe seleccionar una sala.')

        if not rut:
            self.add_error('rut','El RUT es requerido.')
        

        if sala:

            if not sala.habilitada:
                self.add_error('sala','Esta sala no esta habilitada por el administrador')
            
            comienzo = timezone.now()
            fin = comienzo + timedelta(hours=2)

            duplicacion = sala.reserva_set.filter(
                hora_termino__gt = comienzo,
                hora_comienzo__lt = fin
            ).exists()

            if duplicacion:
                self.add_error('sala', 'La sala ya esta reservada en el intervalo de 2 horas a partir de este momento.')
        
        return cleaned_data
        