from django.urls import path, re_path
from . import views

app_name = 'startup'

urlpatterns = [
    path('submit/', views.submit_idea, name='submit'),
    re_path(r'^status/(?P<job_id>[0-9a-f]{32})/$', views.validation_status, name='validation_status'),
    path('ideas/', views.list_ideas, name='list'),
]
