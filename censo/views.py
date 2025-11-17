from django.shortcuts import render, redirect
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from comunidad_project.mixins import DatabaseMixin, EncargadoRequiredMixin

class ListaPersonasView(EncargadoRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'censo/lista_personas.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Obtener tipo de usuario
        user_profile = self.get_user_profile(user.id)
        user_tipo = user_profile['tipo_usuario'] if user_profile else 'encargado'
        
        query = """
        SELECT p.*, f.id as familia_id, v.numero_casa, z.sector,
               CONCAT(p.nombres, ' ', p.apellidos) as nombre_completo,
               CASE WHEN p.responsable_bolsa THEN 'Sí' ELSE 'No' END as es_responsable,
               EXTRACT(YEAR FROM AGE(p.fecha_nacimiento)) as edad
        FROM personas p
        JOIN familias f ON p.familia_id = f.id
        JOIN viviendas v ON f.vivienda_id = v.id
        JOIN zonas_geograficas z ON v.zona_id = z.id
        WHERE p.activo = true
        """
        
        # Si es encargado, solo ve sus censados
        if user_tipo == 'encargado':
            query += " AND f.censado_por = %s"
            context['personas'] = self.execute_query(query, [user.id])
        else:
            context['personas'] = self.execute_query(query)
        
        context['user_tipo'] = user_tipo
        return context

class AgregarPersonaView(EncargadoRequiredMixin, DatabaseMixin, TemplateView):
    template_name = 'censo/agregar_persona.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener zonas disponibles
        context['zonas'] = self.execute_query("SELECT id, sector, calle_vereda FROM zonas_geograficas")
        return context
    
    def post(self, request, *args, **kwargs):
        # Lógica para insertar nueva persona usando SQL puro
        try:
            # Aquí iría la inserción en múltiples tablas
            messages.success(request, "Persona agregada correctamente.")
        except Exception as e:
            messages.error(request, f"Error al agregar persona: {e}")
        
        return redirect('censo:lista_personas')