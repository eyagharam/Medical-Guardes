from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Garde, EchangeGarde
from .forms import GardeForm, EchangeGardeForm
from django.utils import timezone
from messagerie.models import Conversation, Message

@login_required
def liste_gardes(request):
    gardes = Garde.objects.filter(status='disponible').exclude(medecin=request.user).order_by('date_debut')
    
    if hasattr(request.user, 'role') and request.user.role == 'medecin':
        mes_gardes = Garde.objects.filter(medecin=request.user)
    else:
        mes_gardes = Garde.objects.none()
    
    context = {
        'gardes_disponibles': gardes,
        'mes_gardes': mes_gardes,
    }
    return render(request, 'gardes/liste_gardes.html', context)

@login_required
def detail_garde(request, garde_id):
    garde = get_object_or_404(Garde, id=garde_id)
    demandes = []
    if garde.medecin == request.user:
        demandes = EchangeGarde.objects.filter(garde_origine=garde, status='en_attente').order_by('-date_demande')
    return render(request, 'gardes/detail_garde.html', {'garde': garde, 'demandes': demandes})

@login_required
def proposer_garde(request):
    if request.method == 'POST':
        form = GardeForm(request.POST)
        if form.is_valid():
            garde = form.save(commit=False)
            garde.medecin = request.user
            garde.status = 'disponible'
            garde.save()
            messages.success(request, 'Votre garde a été proposée avec succès !')
            return redirect('gardes:mes_gardes')
    else:
        form = GardeForm()
    
    return render(request, 'gardes/proposer_garde.html', {'form': form})

@login_required
def mes_gardes(request):
    gardes = Garde.objects.filter(medecin=request.user).order_by('-date_debut')
    return render(request, 'gardes/mes_gardes.html', {'gardes': gardes})

@login_required
def echanger_garde(request, garde_id):
    garde = get_object_or_404(Garde, id=garde_id)
    
    # Désactiver l'échange par le propriétaire de la garde
    if garde.medecin == request.user:
         messages.error(request, "Vous ne pouvez pas échanger une garde que vous avez vous-même proposée.")
         return redirect('gardes:detail_garde', garde_id=garde.id)

    if request.method == 'POST':
        form = EchangeGardeForm(request.POST)
        if form.is_valid():
            echange = form.save(commit=False)
            messages.error(request, "Cette action n'est pas autorisée.")
            return redirect('gardes:detail_garde', garde_id=garde.id)
    else:
        form = EchangeGardeForm()
        
    return render(request, 'gardes/echanger_garde.html', {'form': form, 'garde': garde})

@login_required
def postuler_garde(request, garde_id):
    garde = get_object_or_404(Garde, id=garde_id)
    if garde.medecin == request.user:
        messages.error(request, "Vous ne pouvez pas postuler à votre propre garde.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    if garde.status != 'disponible':
        messages.error(request, "Cette garde n'est pas disponible pour postulation.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    echange = EchangeGarde.objects.create(
        garde_origine=garde,
        medecin_demandeur=request.user,
        medecin_remplacant=request.user,
        status='en_attente'
    )
    owner = garde.medecin
    requester = request.user
    conversation = Conversation.objects.filter(participants=owner).filter(participants=requester).first()
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(owner, requester)
    Message.objects.create(
        conversation=conversation,
        sender=requester,
        content=f"Je souhaite postuler à votre garde: {garde.hopital} ({garde.service}) du {garde.date_debut.strftime('%d/%m/%Y %H:%M')} au {garde.date_fin.strftime('%d/%m/%Y %H:%M')}."
    )
    messages.success(request, "Votre demande a été envoyée au propriétaire de la garde.")
    return redirect('gardes:detail_garde', garde_id=garde.id)

@login_required
def accepter_echange(request, echange_id):
    echange = get_object_or_404(EchangeGarde, id=echange_id)
    garde = echange.garde_origine
    if garde.medecin != request.user:
        messages.error(request, "Vous n'êtes pas autorisé à valider cette demande.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    if garde.status != 'disponible':
        messages.error(request, "Cette garde n'est plus disponible pour échange.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    if echange.status != 'en_attente':
        messages.info(request, "Cette demande a déjà été traitée.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    # Valider l'échange: attribuer la garde au remplaçant
    echange.status = 'accepte'
    echange.date_validation = timezone.now()
    echange.save()
    # Annuler toutes les autres demandes en attente pour cette même garde
    EchangeGarde.objects.filter(garde_origine=garde, status='en_attente').exclude(id=echange.id).update(
        status='annule',
        date_validation=timezone.now()
    )
    garde.medecin = echange.medecin_remplacant
    garde.status = 'reservee'
    garde.save()
    messages.success(request, "Échange accepté. La garde a été attribuée au remplaçant.")
    return redirect('gardes:detail_garde', garde_id=garde.id)

@login_required
def refuser_echange(request, echange_id):
    echange = get_object_or_404(EchangeGarde, id=echange_id)
    garde = echange.garde_origine
    if garde.medecin != request.user:
        messages.error(request, "Vous n'êtes pas autorisé à refuser cette demande.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    if garde.status != 'disponible':
        messages.error(request, "Cette garde n'est plus disponible pour échange.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    if echange.status != 'en_attente':
        messages.info(request, "Cette demande a déjà été traitée.")
        return redirect('gardes:detail_garde', garde_id=garde.id)
    echange.status = 'refuse'
    echange.date_validation = timezone.now()
    echange.save()
    messages.success(request, "Demande d'échange refusée.")
    return redirect('gardes:detail_garde', garde_id=garde.id)

@login_required
def calendrier(request):
    # Fetch all guards for the user (both assigned and potential ones if needed)
    events = []
    gardes = Garde.objects.filter(medecin=request.user)
    
    for garde in gardes:
        events.append({
            'title': f"Garde: {garde.hopital}",
            'start': garde.date_debut,
            'end': garde.date_fin,
            'color': '#3498db' if garde.status == 'disponible' else '#27ae60'
        })
        
    return render(request, 'gardes/calendrier.html', {'events': events})

@login_required
def events_api(request):
    gardes = Garde.objects.filter(medecin=request.user)
    events = []
    for g in gardes:
        events.append({
            'id': g.id,
            'title': f"{g.hopital} - {g.service}",
            'start': g.date_debut.isoformat(),
            'end': g.date_fin.isoformat(),
            'color': '#27ae60' if g.status == 'reservee' else '#3498db'
        })
    return JsonResponse(events, safe=False)
