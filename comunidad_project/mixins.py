from django.db import connection
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib import messages
import json

class DatabaseMixin:
    """Mixin para ejecutar consultas SQL directamente"""
    
    def execute_query(self, query, params=None, fetch=True):
        """
        Ejecuta una consulta SQL y retorna los resultados
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, params or [])
                if fetch and query.strip().upper().startswith('SELECT'):
                    columns = [col[0] for col in cursor.description]
                    results = []
                    for row in cursor.fetchall():
                        results.append(dict(zip(columns, row)))
                    return results
                elif not fetch and query.strip().upper().startswith('INSERT'):
                    # Retornar el ID del último registro insertado
                    return cursor.lastrowid
                else:
                    return cursor.rowcount
        except Exception as e:
            print(f"Error en consulta SQL: {e}")
            return None
    
    def get_user_profile(self, user_id):
        """Obtiene el perfil completo del usuario"""
        query = """
        SELECT up.*, z.estado, z.municipio, z.parroquia, z.sector, z.calle_vereda
        FROM usuarios_perfil up 
        LEFT JOIN zonas_geograficas z ON up.zona_id = z.id 
        WHERE up.user_id = %s
        """
        result = self.execute_query(query, [user_id])
        return result[0] if result else None
    
    def insert_usuario(self, user_data):
        """Inserta un nuevo usuario en la tabla usuarios_perfil"""
        query = """
        INSERT INTO usuarios_perfil (
            user_id, tipo_usuario, telefono, activo
        ) VALUES (%s, %s, %s, %s)
        """
        return self.execute_query(query, [
            user_data['user_id'],
            user_data['tipo_usuario'],
            user_data.get('telefono', ''),
            user_data.get('activo', True)
        ], fetch=False)

class RolRequiredMixin(UserPassesTestMixin):
    """Mixin para verificar el rol del usuario"""
    roles_requeridos = []
    
    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False
        
        # Obtener el tipo de usuario desde la base de datos
        query = "SELECT tipo_usuario FROM usuarios_perfil WHERE user_id = %s"
        result = DatabaseMixin().execute_query(query, [user.id])
        
        if result:
            user_tipo = result[0]['tipo_usuario']
            return user_tipo in self.roles_requeridos or user.is_superuser
        
        return False

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permisos para acceder a esta página.")
        return redirect('core:dashboard')

class EncargadoRequiredMixin(RolRequiredMixin):
    roles_requeridos = ['encargado', 'jefe', 'superadmin']

class JefeRequiredMixin(RolRequiredMixin):
    roles_requeridos = ['jefe', 'superadmin']

class SuperAdminRequiredMixin(RolRequiredMixin):
    roles_requeridos = ['superadmin']