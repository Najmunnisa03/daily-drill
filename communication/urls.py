from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.chat_view, name='group_chat'),
    path('api/messages/', views.get_messages, name='get_messages'),
    path('api/send/', views.send_message, name='send_message'),
]
