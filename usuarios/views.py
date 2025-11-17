from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.views.generic import CreateView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from comunidad_project.mixins import DatabaseMixin, SuperAdminRequiredMixin

class RegistroView(CreateView):
    template_name = 'registro.html'  # ← Debe apuntar al template principal
    form_class = UserCreationForm
    success_url = reverse_lazy('core:dashboard')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(username=username, password=password)
        
        if user:
            # Insertar en usuarios_perfil con tipo por defecto 'encargado'
            db_mixin = DatabaseMixin()
            db_mixin.insert_usuario({
                'user_id': user.id,
                'tipo_usuario': 'encargado',
                'telefono': '',
                'activo': True
            })
            
            login(self.request, user)
            messages.success(self.request, "¡Registro exitoso! Bienvenido al sistema.")
        
        return redirect(self.success_url)

class PerfilView(LoginRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'usuarios/perfil.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_profile = self.get_user_profile(self.request.user.id)
        context['user_profile'] = user_profile
        return context

class ListaUsuariosView(SuperAdminRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'usuarios/lista_usuarios.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        query = """
        SELECT u.id, u.username, u.first_name, u.last_name, u.email, 
               u.is_active, u.date_joined,
               up.tipo_usuario, up.telefono, up.activo
        FROM auth_user u
        JOIN usuarios_perfil up ON u.id = up.user_id
        ORDER BY up.tipo_usuario, u.username
        """
        context['usuarios'] = self.execute_query(query)
        return context