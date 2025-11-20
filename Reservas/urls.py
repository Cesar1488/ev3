from django.urls import path
from . import views

urlpatterns = [
    path('',views.home, name='home'),
    path('sala/<int:pk>/', views.detalle_sala,name='detalle_sala'),
    path('reservar/',views.reservar,name='reservar'),
    path('reserva_exito/',views.reserva_exito,name='reserva_exito'),
]