from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('me/', views.me, name='me'),
    path('forgot-password/', views.password_reset_request, name='forgot_password'),
    path('reset-password/', views.password_reset_confirm, name='reset_password'),
]
