from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('core.urls')), 
    
    path('auth/', include('usuarios.urls')),
    path('censo/', include('censo.urls')),
    path('operativos/', include('operativos.urls')),
    path('reportes/', include('reportes.urls')),
    
    # Logout simplificado
    path('logout/', LogoutView.as_view(next_page='core:home'), name='logout'),
]