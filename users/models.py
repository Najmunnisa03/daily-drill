from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# ADD THIS NEW MODEL AT THE TOP
class StudentGroup(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="e.g., The Achievers")

    def __str__(self):
        return self.name

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    streak_count = models.IntegerField(default=0)
    group = models.ForeignKey(StudentGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name="profiles")
    image = models.ImageField(upload_to='profile_images/', default='profile_images/default.png')
    phone_no = models.CharField(max_length=15, blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

# This "signal" automatically creates a Profile when a new User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created and not instance.is_staff: # Only create for students
        Profile.objects.create(user=instance)

# This "signal" saves the profile when the User is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()