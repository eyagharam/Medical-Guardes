
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('liste/', views.liste_gardes, name='liste_gardes'),
    path('proposer/', views.proposer_garde, name='proposer_garde'),
    path('mes-gardes/', views.mes_gardes, name='mes_gardes'),
    path('garde/<int:garde_id>/', views.detail_garde, name='detail_garde'),
    path('calendrier/', views.calendrier, name='calendrier'),
    path('echanger/<int:garde_id>/', views.echanger_garde, name='echanger_garde'),
]