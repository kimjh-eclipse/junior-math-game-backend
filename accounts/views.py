from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import User, GameSession
from .serializers import UserSerializer, GameSessionSerializer


def home(request):
    return render(request, 'accounts/home.html')


@login_required
def dashboard(request):
    user = request.user
    recent_sessions = GameSession.objects.filter(user=user)[:5]
    context = {
        'user': user,
        'recent_sessions': recent_sessions,
    }
    return render(request, 'accounts/dashboard.html', context)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class GameSessionListCreateView(generics.ListCreateAPIView):
    serializer_class = GameSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return GameSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        game_session = serializer.save(user=self.request.user)
        
        # 사용자 통계 업데이트
        user = self.request.user
        user.total_games_played += 1
        if game_session.completed:
            user.total_score += game_session.score
        user.save()


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_stats(request):
    user = request.user
    stats = {
        'total_games': user.total_games_played,
        'total_score': user.total_score,
        'average_score': user.total_score / max(user.total_games_played, 1),
        'recent_sessions': GameSessionSerializer(
            GameSession.objects.filter(user=user)[:5], 
            many=True
        ).data
    }
    return Response(stats)