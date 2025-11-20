from django.shortcuts import render, redirect, get_object_or_404
from .models import Sala, Reserva
from .forms import ReservaForm
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages
from django.core.exceptions import ValidationError

# Create your views here.

def home(request):
    salas = Sala.objects.all()


    lista = []
    for sala in salas:
        reserva_activa = sala.reservas_activas().first()
        lista.append({
            'sala': sala,
            'disponible':sala.esta_disponible,
            'reserva_activa':reserva_activa,
        })
    return render(request, 'home.html' ,{'salas':lista})



#------------------------------------------------------------#



def detalle_sala(request,pk):
    sala = get_object_or_404(Sala, pk=pk)
    reserva_activa = sala.reservas_activas().first()
    context = {
        'sala':sala,
        'reserva':reserva_activa
    }

    return render(request, 'sala.html',context)



#----------------------------------------------------------------#


def reservar(request):
    #obtener el ID de sala del parametro GET


    sala_id = request.GET.get('sala')
    data_inicial = {}
    sala = None

    if sala_id: #Si una sala tiene un id
        try: 
            sala = Sala.objects.get(pk=sala_id)
            data_inicial['sala'] = sala #cargamos la sala en el formulario
        except ValueError:
            messages.error(request, 'ID de sala invalido.')
            return redirect('home')


    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False) #guardar sin commit para establecer las horas


            #si el form es valido, establecer las horas 
            reserva.hora_comienzo = timezone.now() 
            reserva.hora_termino = reserva.hora_comienzo + timedelta(hours=2)

            try:
                reserva.full_clean()
                reserva.save()
                messages.success(request, f'Reserva de {reserva.sala.nombre} creada exitosamente por 2 horas.')

                request.session['ultima_reserva:id'] = reserva.id
                return redirect('reserva_exito')


            except ValidationError as e:  #validacion del modelo
            
                form.add_error(None, f'Error inesperado: {str(e)}')
                #si captura algun error inesperado que salga esto

            except Exception as e: #validacion de errores
                form.add_error(None,f'Error al guardar la reserva: {str(e)}')
    else:
        #si existe la data_inicial, es decir, el form esta validado
        #que cree el formulario
        form = ReservaForm(initial=data_inicial) #IMPORTANTE LA NOMENCLATURA, el argumento es INITIAL en ingles
    return render(request, 'reservar.html', {'form':form, 'inicial_sala_id':sala_id})



#---------------------------------------------------------------------#



def reserva_exito(request):
    rid = request.session.pop('ultima_reserva_id', None) #usar la clave de la sesion
    reserva = None
    if rid:
        try:
            reserva = Reserva.objects.get(pk=rid)
        except Reserva.DoesNotExist:
            messages.error(request,'No se pudo encontrar el detalle de la ultima reserva.')
    return render(request, 'reserva_exito.html', {'reserva':reserva})
