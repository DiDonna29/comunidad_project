from django.urls import path
from . import views

app_name = 'operativos'

urlpatterns = [
    path('', views.ListaOperativosView.as_view(), name='lista_operativos'),
]