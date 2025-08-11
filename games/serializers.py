from rest_framework import serializers
from .models import GameResult


class GameResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameResult
        fields = ('id', 'problem_text', 'user_answer', 'correct_answer', 'is_correct', 'time_taken', 'created_at')
        read_only_fields = ('id', 'is_correct', 'created_at')