from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from .models import GameSession

User = get_user_model()


class UserModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            display_name='테스트유저',
            age=10,
            grade=4
        )

    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.display_name, '테스트유저')
        self.assertEqual(self.user.age, 10)
        self.assertEqual(self.user.grade, 4)
        self.assertEqual(self.user.total_games_played, 0)
        self.assertEqual(self.user.total_score, 0)

    def test_user_name_property(self):
        # display_name이 있는 경우
        self.assertEqual(self.user.name, '테스트유저')
        
        # display_name이 없는 경우
        user_no_display = User.objects.create_user(
            email='test2@example.com',
            password='testpass123',
            first_name='홍길동'
        )
        self.assertEqual(user_no_display.name, '홍길동')
        
        # 둘 다 없는 경우
        user_no_name = User.objects.create_user(
            email='test3@example.com',
            password='testpass123'
        )
        self.assertEqual(user_no_name.name, 'test3')

    def test_user_str_method(self):
        self.assertEqual(str(self.user), 'test@example.com')


class GameSessionModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.game_session = GameSession.objects.create(
            user=self.user,
            game_type='math_quiz',
            score=85,
            difficulty='easy',
            duration=120,
            completed=True
        )

    def test_game_session_creation(self):
        self.assertEqual(self.game_session.user, self.user)
        self.assertEqual(self.game_session.game_type, 'math_quiz')
        self.assertEqual(self.game_session.score, 85)
        self.assertEqual(self.game_session.difficulty, 'easy')
        self.assertEqual(self.game_session.duration, 120)
        self.assertTrue(self.game_session.completed)

    def test_game_session_str_method(self):
        expected = f"{self.user.name} - math_quiz (85점)"
        self.assertEqual(str(self.game_session), expected)


class AccountsViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            display_name='테스트유저'
        )

    def test_home_view(self):
        response = self.client.get(reverse('accounts:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '어린이 수학 게임')

    def test_dashboard_view_requires_login(self):
        response = self.client.get(reverse('accounts:dashboard'))
        self.assertRedirects(response, '/accounts/login/?next=/dashboard/')

    def test_dashboard_view_with_login(self):
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('accounts:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '테스트유저님의 대시보드')


class AccountsAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            display_name='테스트유저',
            age=10,
            grade=4
        )
        
        # 테스트용 게임 세션 생성
        GameSession.objects.create(
            user=self.user,
            game_type='math_quiz',
            score=85,
            difficulty='easy',
            duration=120,
            completed=True
        )
        GameSession.objects.create(
            user=self.user,
            game_type='math_quiz',
            score=92,
            difficulty='medium',
            duration=180,
            completed=True
        )

    def test_user_profile_get_without_auth(self):
        url = reverse('accounts:profile')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_profile_get_with_auth(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('accounts:profile')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@example.com')
        self.assertEqual(response.data['display_name'], '테스트유저')
        self.assertEqual(response.data['age'], 10)
        self.assertEqual(response.data['grade'], 4)

    def test_user_profile_update(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('accounts:profile')
        data = {
            'display_name': '수정된이름',
            'age': 11,
            'grade': 5
        }
        response = self.client.patch(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['display_name'], '수정된이름')
        self.assertEqual(response.data['age'], 11)
        self.assertEqual(response.data['grade'], 5)

    def test_game_session_list_without_auth(self):
        url = reverse('accounts:game-sessions')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_game_session_list_with_auth(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('accounts:game-sessions')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_game_session_create(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('accounts:game-sessions')
        data = {
            'game_type': 'new_game',
            'score': 95,
            'difficulty': 'hard',
            'duration': 200,
            'completed': True
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(GameSession.objects.count(), 3)
        
        # 사용자 통계 업데이트 확인
        self.user.refresh_from_db()
        self.assertEqual(self.user.total_games_played, 3)
        self.assertEqual(self.user.total_score, 272)  # 85 + 92 + 95

    def test_user_stats_without_auth(self):
        url = reverse('accounts:user-stats')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_stats_with_auth(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('accounts:user-stats')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_games'], self.user.total_games_played)
        self.assertEqual(response.data['total_score'], self.user.total_score)
        self.assertIn('average_score', response.data)
        self.assertIn('recent_sessions', response.data)
        self.assertEqual(len(response.data['recent_sessions']), 2)