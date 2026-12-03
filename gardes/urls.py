from django.urls import path
from . import views

app_name = 'gardes'

urlpatterns = [
    path('', views.liste_gardes, name='liste'),
    path('proposer/', views.proposer_garde, name='proposer_garde'),
    path('mes-gardes/', views.mes_gardes, name='mes_gardes'),
    path('calendrier/', views.calendrier, name='calendrier'),
    path('<int:garde_id>/', views.detail_garde, name='detail_garde'),
    path('echanger/<int:garde_id>/', views.echanger_garde, name='echanger_garde'),
    path('postuler/<int:garde_id>/', views.postuler_garde, name='postuler_garde'),
    path('echange/<int:echange_id>/accepter/', views.accepter_echange, name='accepter_echange'),
    path('echange/<int:echange_id>/refuser/', views.refuser_echange, name='refuser_echange'),
    path('api/events/', views.events_api, name='events_api'),
]
