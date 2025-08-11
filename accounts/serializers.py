from rest_framework import serializers
from .models import User, GameSession


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'display_name', 'age', 'grade', 'avatar', 
                 'total_games_played', 'total_score', 'first_name', 'last_name')
        read_only_fields = ('id', 'total_games_played', 'total_score')


class GameSessionSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    
    class Meta:
        model = GameSession
        fields = ('id', 'user', 'user_name', 'game_type', 'score', 'difficulty', 
                 'duration', 'completed', 'created_at')
        read_only_fields = ('id', 'created_at')