from django.db.models import Avg
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import GameResult
from .serializers import GameResultSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_answer(request):
    """사용자의 답안을 제출하고 결과를 저장"""
    problem_text = request.data.get('problem_text')
    correct_answer = request.data.get('correct_answer')
    user_answer = request.data.get('user_answer')
    time_taken = request.data.get('time_taken', 0)
    
    is_correct = int(user_answer) == int(correct_answer)
    
    game_result = GameResult.objects.create(
        user=request.user,
        problem_text=problem_text,
        correct_answer=int(correct_answer),
        user_answer=int(user_answer),
        is_correct=is_correct,
        time_taken=float(time_taken)
    )
    
    response_data = {
        'is_correct': is_correct,
        'correct_answer': int(correct_answer),
        'user_answer': int(user_answer),
        'time_taken': float(time_taken)
    }
    
    return Response(response_data)


class GameResultListView(generics.ListAPIView):
    serializer_class = GameResultSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return GameResult.objects.filter(user=self.request.user).order_by('-created_at')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def game_statistics(request):
    """사용자의 게임 통계 정보"""
    user = request.user
    results = GameResult.objects.filter(user=user)
    
    total_problems = results.count()
    correct_answers = results.filter(is_correct=True).count()
    accuracy = (correct_answers / total_problems * 100) if total_problems > 0 else 0
    
    return Response({
        'total_problems': total_problems,
        'correct_answers': correct_answers,
        'accuracy': round(accuracy, 2),
        'average_time': round(results.aggregate(avg_time=Avg('time_taken'))['avg_time'] or 0, 2)
    })