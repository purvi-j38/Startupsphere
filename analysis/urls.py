from django.urls import path
from . import views

app_name = 'analysis'

urlpatterns = [
    path('report/<int:analysis_id>/', views.report_detail, name='report_detail'),
]
