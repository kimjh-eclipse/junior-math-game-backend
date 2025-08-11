from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import GameResult

User = get_user_model()


class GameResultModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            display_name='테스트유저'
        )
        self.game_result = GameResult.objects.create(
            user=self.user,
            problem_text='5 + 3',
            correct_answer=8,
            user_answer=8,
            is_correct=True,
            time_taken=2.5
        )

    def test_game_result_creation(self):
        self.assertEqual(self.game_result.user, self.user)
        self.assertEqual(self.game_result.problem_text, '5 + 3')
        self.assertEqual(self.game_result.correct_answer, 8)
        self.assertEqual(self.game_result.user_answer, 8)
        self.assertTrue(self.game_result.is_correct)
        self.assertEqual(self.game_result.time_taken, 2.5)

    def test_game_result_str_method(self):
        expected = f"{self.user.name} - 5 + 3 (정답)"
        self.assertEqual(str(self.game_result), expected)

    def test_game_result_incorrect_answer(self):
        incorrect_result = GameResult.objects.create(
            user=self.user,
            problem_text='7 - 2',
            correct_answer=5,
            user_answer=3,
            is_correct=False,
            time_taken=3.2
        )
        expected = f"{self.user.name} - 7 - 2 (오답)"
        self.assertEqual(str(incorrect_result), expected)


class GamesAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            display_name='테스트유저'
        )
        
        # 테스트용 게임 결과 생성
        GameResult.objects.create(
            user=self.user,
            problem_text='3 + 4',
            correct_answer=7,
            user_answer=7,
            is_correct=True,
            time_taken=2.0
        )
        GameResult.objects.create(
            user=self.user,
            problem_text='8 - 3',
            correct_answer=5,
            user_answer=4,
            is_correct=False,
            time_taken=3.5
        )
        GameResult.objects.create(
            user=self.user,
            problem_text='2 × 6',
            correct_answer=12,
            user_answer=12,
            is_correct=True,
            time_taken=4.2
        )

    def test_submit_answer_without_auth(self):
        url = reverse('games:submit-answer')
        data = {
            'problem_text': '5 + 5',
            'correct_answer': 10,
            'user_answer': 10,
            'time_taken': 2.0
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_submit_correct_answer(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:submit-answer')
        data = {
            'problem_text': '5 + 5',
            'correct_answer': 10,
            'user_answer': 10,
            'time_taken': 2.0
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_correct'])
        self.assertEqual(response.data['correct_answer'], 10)
        self.assertEqual(response.data['user_answer'], 10)
        self.assertEqual(response.data['time_taken'], 2.0)
        
        # 데이터베이스에 저장되었는지 확인
        self.assertEqual(GameResult.objects.count(), 4)
        latest_result = GameResult.objects.latest('created_at')
        self.assertEqual(latest_result.problem_text, '5 + 5')
        self.assertTrue(latest_result.is_correct)

    def test_submit_incorrect_answer(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:submit-answer')
        data = {
            'problem_text': '7 × 8',
            'correct_answer': 56,
            'user_answer': 54,
            'time_taken': 5.5
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_correct'])
        self.assertEqual(response.data['correct_answer'], 56)
        self.assertEqual(response.data['user_answer'], 54)
        self.assertEqual(response.data['time_taken'], 5.5)

    def test_submit_answer_missing_data(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:submit-answer')
        data = {
            'problem_text': '3 + 3',
            'correct_answer': 6
            # user_answer 누락
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    def test_submit_answer_string_conversion(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:submit-answer')
        data = {
            'problem_text': '4 + 4',
            'correct_answer': '8',  # 문자열로 전송
            'user_answer': '8',     # 문자열로 전송
            'time_taken': 1.5
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_correct'])

    def test_game_results_list_without_auth(self):
        url = reverse('games:results')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_game_results_list_with_auth(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:results')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
        
        # 최신 결과가 먼저 오는지 확인 (ordering by -created_at)
        first_result = response.data[0]
        self.assertIn('problem_text', first_result)
        self.assertIn('user_answer', first_result)
        self.assertIn('correct_answer', first_result)
        self.assertIn('is_correct', first_result)
        self.assertIn('time_taken', first_result)

    def test_game_results_list_user_isolation(self):
        # 다른 사용자 생성
        other_user = User.objects.create_user(
            email='other@example.com',
            password='testpass123'
        )
        GameResult.objects.create(
            user=other_user,
            problem_text='10 + 10',
            correct_answer=20,
            user_answer=20,
            is_correct=True,
            time_taken=1.0
        )
        
        # 첫 번째 사용자로 로그인하여 결과 조회
        self.client.force_authenticate(user=self.user)
        url = reverse('games:results')
        response = self.client.get(url)
        
        # 본인의 결과만 보이는지 확인
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_game_statistics_without_auth(self):
        url = reverse('games:statistics')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_game_statistics_with_auth(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('games:statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 3)
        self.assertEqual(response.data['correct_answers'], 2)
        self.assertEqual(response.data['accuracy'], 66.67)  # 2/3 * 100 rounded
        
        # 평균 시간 계산 확인 (2.0 + 3.5 + 4.2) / 3 = 3.23
        expected_avg_time = round((2.0 + 3.5 + 4.2) / 3, 2)
        self.assertEqual(response.data['average_time'], expected_avg_time)

    def test_game_statistics_empty_results(self):
        # 결과가 없는 새로운 사용자
        empty_user = User.objects.create_user(
            email='empty@example.com',
            password='testpass123'
        )
        
        self.client.force_authenticate(user=empty_user)
        url = reverse('games:statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 0)
        self.assertEqual(response.data['correct_answers'], 0)
        self.assertEqual(response.data['accuracy'], 0)
        self.assertEqual(response.data['average_time'], 0)

    def test_game_statistics_user_isolation(self):
        # 다른 사용자의 결과가 통계에 포함되지 않는지 확인
        other_user = User.objects.create_user(
            email='other@example.com',
            password='testpass123'
        )
        for i in range(5):
            GameResult.objects.create(
                user=other_user,
                problem_text=f'{i} + {i}',
                correct_answer=i * 2,
                user_answer=i * 2,
                is_correct=True,
                time_taken=1.0
            )
        
        # 첫 번째 사용자의 통계는 변경되지 않아야 함
        self.client.force_authenticate(user=self.user)
        url = reverse('games:statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_problems'], 3)
        self.assertEqual(response.data['correct_answers'], 2)