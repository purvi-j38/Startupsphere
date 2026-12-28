from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('password-change/', views.change_password_view, name='password_change'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path(
        'reset/<uidb64>/<token>/',
        views.BrandedPasswordResetConfirmView.as_view(),
        name='password_reset_confirm',
    ),
]
