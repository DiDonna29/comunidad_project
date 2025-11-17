from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path('', views.EstadisticasView.as_view(), name='estadisticas'),
]