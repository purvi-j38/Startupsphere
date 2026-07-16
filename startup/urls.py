from django.urls import path
from . import views

app_name = 'startup'

urlpatterns = [
    path('submit/', views.submit_idea, name='submit'),
    path('ideas/', views.list_ideas, name='list'),
]
