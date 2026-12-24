from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import RoleLoginForm

urlpatterns = [
    path('register/', views.register, name='register'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            authentication_form=RoleLoginForm,
        ),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('waiting/', views.waiting, name='waiting'),
    path('photo/', views.upload_photo, name='upload_photo'),
    path('verify-email/', views.verify_email, name='verify_email'),
]
