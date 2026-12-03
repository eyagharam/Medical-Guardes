from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.utils import timezone
from django.db.models import Sum
from .forms import LoginForm, MedecinRegistrationForm, AdminRegistrationForm, UserUpdateForm, ProfilMedecinUpdateForm
from .models import User, ProfilMedecin
from gardes.models import Garde, EchangeGarde
from messagerie.models import Message

def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name()} !')
            if user.is_medecin():
                return redirect('accounts:dashboard_medecin')
            return redirect('accounts:dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('accounts:login')

def register_medecin(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = MedecinRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                ProfilMedecin.objects.create(user=user)
                login(request, user)
                messages.success(request, 'Compte médecin créé avec succès !')
                return redirect('accounts:dashboard_medecin')
            except Exception as e:
                messages.error(request, "Une erreur est survenue lors de la création du compte. Vérifiez les informations et réessayez.")
    else:
        form = MedecinRegistrationForm()
    
    return render(request, 'accounts/register_medecin.html', {'form': form})

@login_required
def register_admin(request):
    # Seul un superuser déjà connecté peut créer un compte administrateur
    if not request.user.is_superuser:
        return HttpResponseForbidden("Accès réservé aux administrateurs.")

    if request.method == 'POST':
        form = AdminRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Compte administrateur « {user.username} » créé !')
            return redirect('accounts:dashboard')
    else:
        form = AdminRegistrationForm()
    
    return render(request, 'accounts/register_admin.html', {'form': form})

@login_required
def dashboard(request):
    user = request.user
    if user.is_medecin():
        return redirect('accounts:dashboard_medecin')
    total_medecins = User.objects.filter(role='medecin').count()
    gardes_disponibles_count = Garde.objects.filter(status='disponible').count()
    echanges_en_attente = EchangeGarde.objects.filter(status='en_attente').count()
    derniers_medecins = User.objects.filter(role='medecin').order_by('-date_joined')[:5]
    context = {
        'user': user,
        'stats': {
            'total_medecins': total_medecins,
            'gardes_disponibles_count': gardes_disponibles_count,
            'echanges_en_attente': echanges_en_attente,
        },
        'derniers_medecins': derniers_medecins,
    }
    return render(request, 'accounts/dashboard.html', context)

@login_required
def dashboard_medecin(request):
    user = request.user
    profil, created = ProfilMedecin.objects.get_or_create(user=user)
    
    # Statistiques
    now = timezone.now()
    gardes_completees = Garde.objects.filter(medecin=user, status='terminee').count()
    gardes_a_venir = Garde.objects.filter(medecin=user, date_debut__gte=now).count()
    
    # Calcul des revenus (approximatif si tarif_horaire est null)
    # On suppose ici une durée moyenne ou on calcule si possible
    # Pour simplifier, on prend tarif_horaire * durée pour les gardes terminées
    revenus_totaux = 0 # À implémenter plus précisément si besoin
    
    # Prochaines gardes
    prochaines_gardes = Garde.objects.filter(medecin=user, date_debut__gte=now).order_by('date_debut')[:5]
    
    # Gardes disponibles (pour info)
    gardes_disponibles_count = Garde.objects.filter(status='disponible').exclude(medecin=user).count()
    messages_non_lus_count = Message.objects.filter(conversation__participants=user, is_read=False).exclude(sender=user).count()
    echanges_recus_en_attente_count = EchangeGarde.objects.filter(garde_origine__medecin=user, status='en_attente').count()
    
    context = {
        'user': user,
        'profil': profil,
        'stats': {
            'gardes_completees': gardes_completees,
            'gardes_a_venir': gardes_a_venir,
            'revenus_totaux': revenus_totaux,
            'gardes_disponibles_count': gardes_disponibles_count
        },
        'prochaines_gardes': prochaines_gardes,
        'messages_non_lus_count': messages_non_lus_count,
        'echanges_recus_en_attente_count': echanges_recus_en_attente_count
    }
    return render(request, 'accounts/dashboard_medecin.html', context)

@login_required
def profile(request):
    user = request.user
    profil = None
    if user.is_medecin():
        profil, created = ProfilMedecin.objects.get_or_create(user=user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=user)
        profil_form = ProfilMedecinUpdateForm(request.POST, request.FILES, instance=profil) if profil else None
        
        if user_form.is_valid() and (profil_form is None or profil_form.is_valid()):
            user_form.save()
            if profil_form:
                profil_form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès.')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=user)
        profil_form = ProfilMedecinUpdateForm(instance=profil) if profil else None

    context = {
        'user_form': user_form,
        'profil_form': profil_form,
        'user': user
    }
    return render(request, 'accounts/profile.html', context)

def register_choice(request):
    return render(request, 'accounts/register_choice.html')
