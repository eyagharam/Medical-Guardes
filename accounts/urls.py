from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_choice, name='register_choice'),
    path('register/medecin/', views.register_medecin, name='register_medecin'),
    path('register/admin/', views.register_admin, name='register_admin'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/medecin/', views.dashboard_medecin, name='dashboard_medecin'),
    path('profile/', views.profile, name='profile'),
]