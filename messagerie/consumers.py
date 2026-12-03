import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'
        
        # Vérifier l'authentification
        if not self.scope["user"].is_authenticated:
            await self.close()
            return

        # Vérifier si l'utilisateur fait partie de la conversation
        room_id = self.room_name
        is_participant = await self.check_participant(room_id, self.scope["user"])
        
        if not is_participant:
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        # On utilise l'utilisateur connecté via le WebSocket (plus sécurisé)
        sender = self.scope["user"]
        
        room_id = self.room_name
        
        if sender.is_authenticated:
            await self.save_message(room_id, sender, message)
            
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'sender': sender.username, # Ou sender.email si vous préférez afficher l'email
                }
            )
    
    async def chat_message(self, event):
        message = event['message']
        sender = event['sender']
        
        await self.send(text_data=json.dumps({
            'message': message,
            'sender': sender,
        }))
    
    @database_sync_to_async
    def check_participant(self, room_id, user):
        try:
            conversation = Conversation.objects.get(id=room_id)
            return conversation.participants.filter(id=user.id).exists()
        except Conversation.DoesNotExist:
            return False

    @database_sync_to_async
    def save_message(self, room_id, sender, content):
        try:
            conversation = Conversation.objects.get(id=room_id)
            Message.objects.create(
                conversation=conversation,
                sender=sender,
                content=content
            )
            conversation.save()
        except Conversation.DoesNotExist:
            pass