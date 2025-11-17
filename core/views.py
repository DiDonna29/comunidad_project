from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from comunidad_project.mixins import DatabaseMixin

class DashboardView(LoginRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'core/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Obtener tipo de usuario desde la base de datos
        user_profile = self.get_user_profile(user.id)
        user_tipo = user_profile['tipo_usuario'] if user_profile else 'encargado'
        
        # Estadísticas según el tipo de usuario
        if user_tipo == 'encargado':
            stats = self.get_stats_encargado(user.id)
        elif user_tipo == 'jefe':
            stats = self.get_stats_jefe()
        else:  # superadmin
            stats = self.get_stats_superadmin()
        
        context['stats'] = stats
        context['user_profile'] = user_profile
        context['user_tipo'] = user_tipo
        return context
    
    def get_stats_encargado(self, user_id):
        query = """
        SELECT 
            COUNT(p.id) as total_personas,
            COUNT(CASE WHEN p.responsable_bolsa = true THEN 1 END) as responsables_bolsa,
            COUNT(DISTINCT f.id) as total_familias,
            COUNT(DISTINCT v.id) as total_viviendas
        FROM personas p
        JOIN familias f ON p.familia_id = f.id
        JOIN viviendas v ON f.vivienda_id = v.id
        WHERE f.censado_por = %s AND p.activo = true
        """
        result = self.execute_query(query, [user_id])
        return result[0] if result else {}
    
    def get_stats_jefe(self):
        query = """
        SELECT 
            COUNT(p.id) as total_personas,
            COUNT(CASE WHEN p.responsable_bolsa = true THEN 1 END) as responsables_bolsa,
            COUNT(DISTINCT f.id) as total_familias,
            COUNT(DISTINCT v.id) as total_viviendas,
            COUNT(DISTINCT up.user_id) as total_encargados
        FROM personas p
        JOIN familias f ON p.familia_id = f.id
        JOIN viviendas v ON f.vivienda_id = v.id
        JOIN usuarios_perfil up ON f.censado_por = up.user_id
        WHERE p.activo = true
        """
        result = self.execute_query(query)
        return result[0] if result else {}
    
    def get_stats_superadmin(self):
        query = """
        SELECT 
            COUNT(p.id) as total_personas,
            COUNT(CASE WHEN p.responsable_bolsa = true THEN 1 END) as responsables_bolsa,
            COUNT(DISTINCT f.id) as total_familias,
            COUNT(DISTINCT v.id) as total_viviendas,
            COUNT(DISTINCT up.user_id) as total_usuarios
        FROM personas p
        JOIN familias f ON p.familia_id = f.id
        JOIN viviendas v ON f.vivienda_id = v.id
        JOIN usuarios_perfil up ON f.censado_por = up.user_id
        WHERE p.activo = true
        """
        result = self.execute_query(query)
        return result[0] if result else {}

class HomeView(TemplateView):
    template_name = 'core/home.html'