from django.urls import path

from src.presentation.views.auth import LoginView, LogoutView, RegistroView

urlpatterns = [
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("auth/registro", RegistroView.as_view(), name="auth-registro"),
]
