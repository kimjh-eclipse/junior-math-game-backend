from django.db import models
from accounts.models import User


class GameResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='game_results')
    problem_text = models.CharField(max_length=100)
    correct_answer = models.IntegerField()
    user_answer = models.IntegerField()
    is_correct = models.BooleanField()
    time_taken = models.FloatField(help_text="문제 풀이 시간(초)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.name} - {self.problem_text} ({'정답' if self.is_correct else '오답'})"