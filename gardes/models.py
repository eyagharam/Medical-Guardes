from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Garde(models.Model):
    TYPE_CHOICES = (
        ('nuit', 'Garde de nuit'),
        ('jour', 'Garde de jour'),
        ('weekend', 'Week-end'),
        ('urgence', 'Urgences'),
    )
    
    STATUS_CHOICES = (
        ('disponible', 'Disponible'),
        ('reservee', 'Réservée'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
    )
    
    type_garde = models.CharField(max_length=20, choices=TYPE_CHOICES)
    medecin = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                related_name='gardes', limit_choices_to={'role': 'medecin'})
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()
    hopital = models.CharField(max_length=200)
    service = models.CharField(max_length=100)
    tarif_horaire = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='disponible')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['date_debut']
    
    def __str__(self):
        return f"Garde {self.type_garde} - {self.date_debut.strftime('%d/%m/%Y')}"

class EchangeGarde(models.Model):
    message = models.TextField(blank=True)
    garde_origine = models.ForeignKey(Garde, on_delete=models.CASCADE, related_name='echanges_origine')
    garde_remplacement = models.ForeignKey(Garde, on_delete=models.CASCADE, related_name='echanges_remplacement', null=True, blank=True)
    medecin_demandeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='echanges_demandes', null=True, blank=True)
    medecin_remplacant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='echanges_remplacements', null=True, blank=True)
    date_demande = models.DateTimeField(auto_now_add=True)
    date_validation = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('en_attente', 'En attente'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
        ('annule', 'Annulé'),
    ], default='en_attente')
    
    def __str__(self):
        return f"Échange {self.id} - {self.status}"
