from django.urls import path
from . import views

app_name = 'messagerie'

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('chat/<int:room_id>/', views.chat_room, name='chat_room'),
    path('start/<int:user_id>/', views.start_conversation, name='start_conversation'),
    path('new/', views.new_conversation, name='new_conversation'),
]
