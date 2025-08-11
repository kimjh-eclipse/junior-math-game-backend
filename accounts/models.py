from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    username = None
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    # 어린이를 위한 추가 필드들
    display_name = models.CharField(max_length=50, blank=True, null=True)
    age = models.PositiveIntegerField(blank=True, null=True)
    grade = models.PositiveIntegerField(blank=True, null=True, help_text="학년")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    
    # 게임 통계
    total_games_played = models.PositiveIntegerField(default=0)
    total_score = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.email
    
    @property
    def name(self):
        return self.display_name or self.first_name or self.email.split('@')[0]


class GameSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='game_sessions')
    game_type = models.CharField(max_length=50)
    score = models.PositiveIntegerField(default=0)
    difficulty = models.CharField(max_length=20, default='easy')
    duration = models.PositiveIntegerField(help_text="게임 시간(초)")
    completed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.name} - {self.game_type} ({self.score}점)"