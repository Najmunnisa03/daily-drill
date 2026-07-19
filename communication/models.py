from django.db import models
from django.contrib.auth.models import User
from users.models import StudentGroup

class ChatMessage(models.Model):
    group = models.ForeignKey(StudentGroup, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}"

    class Meta:
        ordering = ['timestamp']
