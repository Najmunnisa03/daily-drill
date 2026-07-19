from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ChatMessage, StudentGroup
from users.models import Profile

@login_required
def chat_view(request):
    try:
        profile = request.user.profile
        my_group = profile.group
    except Profile.DoesNotExist:
        my_group = None
    
    if not my_group:
        return render(request, 'communication/no_group.html')
    
    messages = ChatMessage.objects.filter(group=my_group).select_related('sender')
    
    context = {
        'group': my_group,
        'messages': messages
    }
    return render(request, 'communication/chat_room.html', context)

@login_required
def get_messages(request):
    try:
        profile = request.user.profile
        my_group = profile.group
    except Profile.DoesNotExist:
        return JsonResponse({'error': 'No profile'}, status=400)
        
    if not my_group:
        return JsonResponse({'error': 'No group'}, status=400)

    # Simple polling: get all messages (optimize later with 'after_id')
    messages = ChatMessage.objects.filter(group=my_group).select_related('sender')
    data = []
    for msg in messages:
        data.append({
            'sender': msg.sender.username,
            'content': msg.content,
            'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_me': msg.sender == request.user
        })
    return JsonResponse({'messages': data})

@login_required
@require_POST
def send_message(request):
    content = request.POST.get('content')
    if not content:
        return JsonResponse({'error': 'Empty content'}, status=400)
    
    try:
        profile = request.user.profile
        my_group = profile.group
    except Profile.DoesNotExist:
         return JsonResponse({'error': 'No profile'}, status=400)
    
    if not my_group:
        return JsonResponse({'error': 'No group'}, status=400)
        
    ChatMessage.objects.create(
        group=my_group,
        sender=request.user,
        content=content
    )
    return JsonResponse({'status': 'ok'})
