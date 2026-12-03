from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Conversation, Message
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def inbox(request):
    conversations = Conversation.objects.filter(participants=request.user).order_by('-updated_at')
    
    for conv in conversations:
        conv.other_user = conv.participants.exclude(id=request.user.id).first()
        conv.unread_count = Message.objects.filter(
            conversation=conv, is_read=False
        ).exclude(sender=request.user).count()
    
    return render(request, 'messagerie/inbox.html', {
        'conversations': conversations,
        'current_user': request.user,
    })

@login_required
def chat_room(request, room_id):
    conversation = get_object_or_404(Conversation, id=room_id)
    
    if request.user not in conversation.participants.all():
        return redirect('messagerie:inbox')
    
    other_user = conversation.participants.exclude(id=request.user.id).first()
    messages = Message.objects.filter(conversation=conversation).order_by('timestamp')[:50]
    
    Message.objects.filter(
        conversation=conversation,
        sender=other_user,
        is_read=False
    ).update(is_read=True)
    
    return render(request, 'messagerie/chat_room.html', {
        'conversation': conversation,
        'other_user': other_user,
        'messages': messages,
        'room_name': room_id,
    })

from django.contrib import messages

@login_required
def start_conversation(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    conversation = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=other_user
    ).first()
    
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, other_user)
    
    return redirect('messagerie:chat_room', room_id=conversation.id)

@login_required
def new_conversation(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            other_user = User.objects.get(email=email)
            if other_user == request.user:
                messages.error(request, "Vous ne pouvez pas discuter avec vous-même.")
                return redirect('messagerie:inbox')
            return start_conversation(request, other_user.id)
        except User.DoesNotExist:
            messages.error(request, "Aucun utilisateur trouvé avec cet email.")
    
    return redirect('messagerie:inbox')