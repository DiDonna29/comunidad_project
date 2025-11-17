from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from comunidad_project.mixins import DatabaseMixin, JefeRequiredMixin

class ListaOperativosView(JefeRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'operativos/lista_operativos.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context