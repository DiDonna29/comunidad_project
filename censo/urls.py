from django.urls import path
from . import views

app_name = 'censo'

urlpatterns = [
    path('personas/', views.ListaPersonasView.as_view(), name='lista_personas'),
    path('personas/agregar/', views.AgregarPersonaView.as_view(), name='agregar_persona'),
]