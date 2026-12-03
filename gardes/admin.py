# gardes/admin.py
from django.contrib import admin
from .models import Garde, EchangeGarde

@admin.register(Garde)
class GardeAdmin(admin.ModelAdmin):
    list_display = ['type_garde', 'medecin', 'date_debut', 'hopital', 'status']
    list_filter = ['status', 'type_garde']
    search_fields = ['hopital', 'service', 'medecin__username']

@admin.register(EchangeGarde)
class EchangeGardeAdmin(admin.ModelAdmin):
    list_display = ['garde_origine', 'medecin_demandeur', 'medecin_remplacant', 'status']
    list_filter = ['status']
    search_fields = ['medecin_demandeur__username', 'medecin_remplacant__username']