from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Unified App URLs
    path('', include('core.urls')),
    path('auth/', include('accounts.urls')),
    path('idea/', include('startup.urls')),
    path('analysis/', include('analysis.urls')),
    path('reports/', include('reports.urls')),
    path('dashboard/', include('dashboard.urls')),
]
