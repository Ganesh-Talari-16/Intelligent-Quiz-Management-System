from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = "accounts"   # IMPORTANT for namespacing

urlpatterns = [
    # Login
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='accounts/login.html'),
        name='login'
    ),

    # Logout (CUSTOM)
    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),

    # Register
    path('register/', views.register, name='register'),

    # Profile
    path('profile/', views.profile, name='profile'),
]
