from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from accounts.models import GameSession
from games.models import GameResult

User = get_user_model()


class FullWorkflowIntegrationTest(APITestCase):
    """전체 워크플로우를 테스트하는 통합 테스트"""
    
    def setUp(self):
        self.user_data = {
            'email': 'student@example.com',
            'password': 'testpass123',
            'display_name': '김학생',
            'age': 10,
            'grade': 4
        }

    def test_complete_user_journey(self):
        """사용자의 전체 여정을 테스트"""
        
        # 1. 사용자 생성
        user = User.objects.create_user(**self.user_data)
        self.client.force_authenticate(user=user)
        
        # 2. 프로필 조회
        profile_url = reverse('accounts:profile')
        response = self.client.get(profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['display_name'], '김학생')
        
        # 3. 게임 플레이 (답안 제출) - 여러 문제
        game_problems = [
            {'problem_text': '5 + 3', 'correct_answer': 8, 'user_answer': 8, 'time_taken': 2.5},
            {'problem_text': '9 - 4', 'correct_answer': 5, 'user_answer': 5, 'time_taken': 3.0},
            {'problem_text': '7 × 2', 'correct_answer': 14, 'user_answer': 12, 'time_taken': 4.5},
            {'problem_text': '15 ÷ 3', 'correct_answer': 5, 'user_answer': 5, 'time_taken': 2.8},
        ]
        
        submit_url = reverse('games:submit-answer')
        for problem in game_problems:
            response = self.client.post(submit_url, problem)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 4. 게임 결과 확인
        results_url = reverse('games:results')
        response = self.client.get(results_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)
        
        # 5. 게임 통계 확인
        stats_url = reverse('games:statistics')
        response = self.client.get(stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 4)
        self.assertEqual(response.data['correct_answers'], 3)  # 하나는 틀림
        self.assertEqual(response.data['accuracy'], 75.0)
        
        # 6. 게임 세션 생성
        session_url = reverse('accounts:game-sessions')
        session_data = {
            'game_type': 'math_quiz',
            'score': 300,
            'difficulty': 'medium',
            'duration': 600,
            'completed': True
        }
        response = self.client.post(session_url, session_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 7. 사용자 통계 확인
        user_stats_url = reverse('accounts:user-stats')
        response = self.client.get(user_stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_games'], 1)
        self.assertEqual(response.data['total_score'], 300)
        
        # 8. 프로필 업데이트
        profile_data = {
            'display_name': '김수학천재',
            'age': 11,
            'grade': 5
        }
        response = self.client.patch(profile_url, profile_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['display_name'], '김수학천재')
        self.assertEqual(response.data['age'], 11)


class UserDataIsolationTest(APITestCase):
    """사용자 데이터 격리를 테스트"""
    
    def setUp(self):
        # 두 명의 사용자 생성
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            password='testpass123',
            display_name='사용자1'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            password='testpass123',
            display_name='사용자2'
        )
        
        # 각각의 게임 결과 생성
        GameResult.objects.create(
            user=self.user1,
            problem_text='2 + 2',
            correct_answer=4,
            user_answer=4,
            is_correct=True,
            time_taken=1.0
        )
        GameResult.objects.create(
            user=self.user2,
            problem_text='3 + 3',
            correct_answer=6,
            user_answer=6,
            is_correct=True,
            time_taken=2.0
        )
        
        # 각각의 게임 세션 생성
        GameSession.objects.create(
            user=self.user1,
            game_type='quiz1',
            score=100,
            difficulty='easy',
            duration=60,
            completed=True
        )
        GameSession.objects.create(
            user=self.user2,
            game_type='quiz2',
            score=200,
            difficulty='hard',
            duration=120,
            completed=True
        )

    def test_game_results_isolation(self):
        """게임 결과 데이터 격리 테스트"""
        
        # 사용자1로 로그인하여 결과 조회
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(reverse('games:results'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['problem_text'], '2 + 2')
        
        # 사용자2로 로그인하여 결과 조회
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(reverse('games:results'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['problem_text'], '3 + 3')

    def test_game_sessions_isolation(self):
        """게임 세션 데이터 격리 테스트"""
        
        # 사용자1로 로그인하여 세션 조회
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(reverse('accounts:game-sessions'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['game_type'], 'quiz1')
        
        # 사용자2로 로그인하여 세션 조회
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(reverse('accounts:game-sessions'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['game_type'], 'quiz2')

    def test_statistics_isolation(self):
        """통계 데이터 격리 테스트"""
        
        # 사용자1 통계
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(reverse('games:statistics'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 1)
        self.assertEqual(response.data['average_time'], 1.0)
        
        # 사용자2 통계
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(reverse('games:statistics'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 1)
        self.assertEqual(response.data['average_time'], 2.0)


class APIErrorHandlingTest(APITestCase):
    """API 오류 처리 테스트"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )

    def test_authentication_required_endpoints(self):
        """인증이 필요한 엔드포인트들 테스트"""
        
        endpoints = [
            reverse('accounts:profile'),
            reverse('accounts:game-sessions'),
            reverse('accounts:user-stats'),
            reverse('games:submit-answer'),
            reverse('games:results'),
            reverse('games:statistics'),
        ]
        
        for endpoint in endpoints:
            with self.subTest(endpoint=endpoint):
                response = self.client.get(endpoint)
                self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_data_submission(self):
        """잘못된 데이터 제출 테스트"""
        
        self.client.force_authenticate(user=self.user)
        
        # 필수 필드 누락
        invalid_data = {
            'problem_text': '5 + 5',
            # correct_answer, user_answer 누락
        }
        
        response = self.client.post(reverse('games:submit-answer'), invalid_data)
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_500_INTERNAL_SERVER_ERROR])

    def test_method_not_allowed(self):
        """허용되지 않은 HTTP 메서드 테스트"""
        
        self.client.force_authenticate(user=self.user)
        
        # GET이 허용되지 않는 submit 엔드포인트
        response = self.client.get(reverse('games:submit-answer'))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        
        # POST가 허용되지 않는 results 엔드포인트
        response = self.client.post(reverse('games:results'))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class PerformanceTest(APITestCase):
    """기본적인 성능 테스트"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        # 대량의 테스트 데이터 생성
        for i in range(100):
            GameResult.objects.create(
                user=self.user,
                problem_text=f'{i} + {i}',
                correct_answer=i * 2,
                user_answer=i * 2,
                is_correct=True,
                time_taken=1.0
            )

    def test_large_dataset_retrieval(self):
        """대량 데이터 조회 테스트"""
        
        response = self.client.get(reverse('games:results'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 100)
        
        response = self.client.get(reverse('games:statistics'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 100)