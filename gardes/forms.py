from django import forms
from .models import Garde, EchangeGarde
from django.utils import timezone

class GardeForm(forms.ModelForm):
    class Meta:
        model = Garde
        fields = ['date_debut', 'date_fin', 'type_garde', 'hopital', 'service', 'description', 'tarif_horaire']
        widgets = {
            'date_debut': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'date_fin': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Description de la garde...', 'class': 'form-control'}),
            'type_garde': forms.Select(attrs={'class': 'form-select'}),
            'hopital': forms.TextInput(attrs={'class': 'form-control'}),
            'service': forms.TextInput(attrs={'class': 'form-control'}),
            'tarif_horaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
        labels = {
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'type_garde': 'Type de garde',
            'hopital': 'Hôpital',
            'service': 'Service',
            'description': 'Description',
            'tarif_horaire': 'Tarif horaire (€)',
        }
    
    def clean(self):
        cleaned_data = super().clean()
        date_debut = cleaned_data.get('date_debut')
        date_fin = cleaned_data.get('date_fin')
        
        if date_debut and date_fin:
            if date_debut >= date_fin:
                raise forms.ValidationError("La date de fin doit être après la date de début.")
            
            if date_debut < timezone.now():
                raise forms.ValidationError("La date de début ne peut pas être dans le passé.")
        
        return cleaned_data

class EchangeGardeForm(forms.ModelForm):
    class Meta:
        model = EchangeGarde
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Expliquez pourquoi vous souhaitez échanger cette garde...'}),
        }