from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('download-pdf/<int:analysis_id>/', views.download_pdf, name='download_pdf'),
    path('toggle-saved/<int:analysis_id>/', views.toggle_saved, name='toggle_saved'),
]
