from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, ProfilMedecin
from django.core.exceptions import ValidationError
import re

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Mot de passe'
    }))

class MedecinRegistrationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'username' in self.fields:
            self.fields.pop('username')
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control', 'placeholder': 'Email professionnel'
    }))
    telephone = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Téléphone'
    }))
    specialite = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Spécialité médicale'
    }))
    numero_ordre = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Numéro d\'ordre'
    }))
    first_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Prénom'
    }))
    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Nom'
    }))
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'telephone', 
                  'specialite', 'numero_ordre']
    
    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        numero_ordre = cleaned_data.get('numero_ordre')
        
        if email:
            # Utiliser l'email comme username et valider l'unicité
            if User.objects.filter(username=email).exists():
                self.add_error('email', "Cet email est déjà utilisé comme identifiant.")
        
        if numero_ordre:
            if User.objects.filter(numero_ordre=numero_ordre).exists():
                self.add_error('numero_ordre', "Ce numéro d'ordre est déjà associé à un compte.")
        
        return cleaned_data
    
    def clean_telephone(self):
        tel = self.cleaned_data.get('telephone')
        if tel and not re.match(r'^\+?1?\d{9,15}$', tel):
            raise ValidationError("Format du téléphone invalide. Ex: +999999999 (max 15 chiffres).")
        return tel
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']  # Utiliser l'email comme username
        user.role = 'medecin'
        user.email = self.cleaned_data['email']
        if commit:
            try:
                user.save()
            except Exception as e:
                raise ValidationError("Impossible de créer le compte. Vérifiez les informations et réessayez.")
        return user

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'telephone', 'specialite', 'numero_ordre', 'adresse', 'ville', 'code_postal']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'specialite': forms.TextInput(attrs={'class': 'form-control'}),
            'numero_ordre': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ProfilMedecinUpdateForm(forms.ModelForm):
    class Meta:
        model = ProfilMedecin
        fields = ['etablissement', 'experience', 'disponibilite', 'tarif_horaire', 'cv']
        widgets = {
            'etablissement': forms.TextInput(attrs={'class': 'form-control'}),
            'experience': forms.NumberInput(attrs={'class': 'form-control'}),
            'disponibilite': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tarif_horaire': forms.NumberInput(attrs={'class': 'form-control'}),
            'cv': forms.FileInput(attrs={'class': 'form-control'}),
        }

class AdminRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'administrateur'
        user.is_staff = True
        user.is_superuser = True
        if commit:
            user.save()
        return user
