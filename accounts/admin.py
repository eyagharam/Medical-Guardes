from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ProfilMedecin

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations professionnelles', {'fields': ('role', 'telephone', 'specialite', 'numero_ordre')}),
    )

@admin.register(ProfilMedecin)
class ProfilMedecinAdmin(admin.ModelAdmin):
    list_display = ('user', 'etablissement', 'disponibilite', 'tarif_horaire')
    exclude = ('tarif_horaire', 'created_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')
