from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    xp = models.IntegerField(default=0)
    level = models.CharField(max_length=50, default='Novice')
    current_streak = models.IntegerField(default=0)
    last_session_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} Profile"

class Session(models.Model):
    INPUT_CHOICES = [
        ('live_audio', 'Live Audio'),
        ('live_video', 'Live Video'),
        ('upload', 'Upload'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    timestamp = models.DateTimeField(auto_now_add=True)
    duration = models.FloatField(help_text="Duration in seconds")
    input_type = models.CharField(max_length=20, choices=INPUT_CHOICES, default='upload')
    
    # Scores (0-100)
    confidence_score = models.FloatField(default=0)
    pace_score = models.FloatField(default=0)
    clarity_score = models.FloatField(default=0)
    filler_words = models.IntegerField(default=0)
    energy_score = models.FloatField(default=0)
    eye_contact_score = models.FloatField(default=0) # Proxy from video
    overall_score = models.FloatField(default=0)
    
    # AI Feedback and Resources
    feedback = models.TextField(blank=True, null=True)
    resource_links = models.JSONField(blank=True, null=True, default=list)

    def __str__(self):
        return f"Session {self.id} for {self.user.username} at {self.timestamp}"

class Badge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    date_awarded = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.user.username}"
