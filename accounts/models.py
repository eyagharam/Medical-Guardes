from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('medecin', 'Médecin'),
        ('administrateur', 'Administrateur'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='medecin')
    telephone = models.CharField(max_length=17, blank=True, validators=[
        RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Format: '+999999999'. Max 15 chiffres.")
    ])
    specialite = models.CharField(max_length=100, blank=True)
    # null=True : plusieurs comptes sans numéro (ex. admins) peuvent coexister,
    # car NULL n'est pas soumis à la contrainte d'unicité (contrairement à '').
    numero_ordre = models.CharField(max_length=50, blank=True, null=True, unique=True)
    date_naissance = models.DateField(null=True, blank=True)
    adresse = models.TextField(blank=True)
    ville = models.CharField(max_length=100, blank=True)
    code_postal = models.CharField(max_length=10, blank=True)
    is_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.numero_ordre:
            self.numero_ordre = None
        super().save(*args, **kwargs)

    def is_medecin(self):
        return self.role == 'medecin'
    
    def is_administrateur(self):
        return self.role == 'administrateur'

class ProfilMedecin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil_medecin')
    etablissement = models.CharField(max_length=200, blank=True)
    experience = models.PositiveIntegerField(default=0)
    disponibilite = models.BooleanField(default=True)
    tarif_horaire = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    cv = models.FileField(upload_to='cvs/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Profil de {self.user.get_full_name()}"